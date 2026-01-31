from telethon import TelegramClient
from telethon.tl.functions.channels import LeaveChannelRequest
from telethon.tl.functions.messages import GetFullChatRequest
from telethon.tl.types import Chat, Channel, ChatParticipantsForbidden
from datetime import datetime, timedelta
import asyncio

# ======================
# ISI DATA KAMU
# ======================
api_id = 12345678 # YOUR API ID HERE
api_hash = "YOUR_API_HASH_HERE"
SESSION_NAME = "userbot_session"

# ======================
# KONFIGURASI
# ======================
DAYS = 30
MEMBER_LIMIT = 300
SCAN_LIMIT = 500
DELAY = 5
MAX_DISPLAY = 30  # Maksimal channel/grup yang ditampilkan

# Keyword untuk di-skip (lowercase)
SKIP_KEYWORDS = ['urgent', 'important', 'family']

client = TelegramClient(SESSION_NAME, api_id, api_hash)

# ======================
# FUNCTION
# ======================
async def last_message_by_me(chat_id):
    async for msg in client.iter_messages(chat_id, limit=SCAN_LIMIT):
        if msg.out:
            return msg.date
    return None

async def get_member_count(entity):
    """Get member count for both Chat and Channel types"""
    try:
        if isinstance(entity, Chat):
            # Regular group chat
            full_chat = await client(GetFullChatRequest(entity.id))
            participants = full_chat.full_chat.participants
            
            # Handle ChatParticipantsForbidden (no permission to see members)
            if isinstance(participants, ChatParticipantsForbidden):
                # Use the count from ChatParticipantsForbidden
                return participants.count if hasattr(participants, 'count') else 0
            
            # Normal ChatParticipants
            if hasattr(participants, 'participants'):
                return len(participants.participants)
            return 0
            
        elif isinstance(entity, Channel):
            # Supergroup or channel
            return entity.participants_count or 0
    except Exception as e:
        print(f"  Error getting member count: {e}")
        return 0

def parse_exclusion_input(user_input, max_number):
    """Parse input seperti '1,3,5-8' menjadi set of numbers"""
    excluded = set()
    
    if not user_input.strip():
        return excluded
    
    parts = user_input.split(',')
    for part in parts:
        part = part.strip()
        if '-' in part:
            # Range seperti 5-8
            try:
                start, end = map(int, part.split('-'))
                excluded.update(range(start, end + 1))
            except:
                pass
        else:
            # Single number
            try:
                num = int(part)
                if 1 <= num <= max_number:
                    excluded.add(num)
            except:
                pass
    
    return excluded

# ======================
# MAIN
# ======================
async def main():
    await client.start()
    now = datetime.now().astimezone()
    
    print("=" * 60)
    print("TELEGRAM LEAVE BOT")
    print("=" * 60)
    print()
    print("Pilih mode:")
    print("1. Scan GRUP")
    print("2. Scan CHANNEL")
    print()
    
    mode = input("Pilih (1/2): ").strip()
    
    if mode not in ['1', '2']:
        print("\nPilihan tidak valid!")
        return
    
    scan_groups = (mode == '1')
    scan_type = "GRUP" if scan_groups else "CHANNEL"
    
    items_to_leave = []
    
    print("\n" + "=" * 60)
    print(f"SCANNING {scan_type}...")
    print("=" * 60)
    
    async for dialog in client.iter_dialogs():
        # Filter berdasarkan mode
        if scan_groups:
            # Mode grup: hanya grup (bukan channel)
            if not dialog.is_group:
                continue
        else:
            # Mode channel: hanya channel (bukan grup biasa)
            if not dialog.is_channel or dialog.is_group:
                continue
        
        # skip kalau admin
        if hasattr(dialog.entity, 'admin_rights') and dialog.entity.admin_rights is not None:
            continue
        
        # skip kalau nama mengandung keyword tertentu
        name_lower = dialog.name.lower()
        if any(keyword in name_lower for keyword in SKIP_KEYWORDS):
            continue
        
        try:
            # Get member count based on type
            members = await get_member_count(dialog.entity)
            
            # Untuk grup, cek member limit
            if scan_groups and members <= MEMBER_LIMIT:
                continue
            
            # Untuk channel, cek last message (optional, bisa di-comment kalau ga perlu)
            if scan_groups:
                # Cek last message dari kamu (hanya untuk grup)
                last_my_msg = await last_message_by_me(dialog.id)
                
                # Kalau pernah posting DAN posting-nya masih dalam DAYS terakhir, skip
                if last_my_msg and last_my_msg > now - timedelta(days=DAYS):
                    continue
            else:
                # Untuk channel, set None (karena biasanya ga bisa posting)
                last_my_msg = None
            
            # Masukkan ke list
            items_to_leave.append({
                'id': dialog.id,
                'name': dialog.name,
                'members': members,
                'last_post': last_my_msg
            })
            
        except Exception as e:
            pass
    
    # Tampilkan hasil (maksimal 30)
    print("\n" + "=" * 60)
    if not items_to_leave:
        print(f"TIDAK ADA {scan_type} YANG MEMENUHI KRITERIA")
        print("=" * 60)
        return
    
    display_items = items_to_leave[:MAX_DISPLAY]
    has_more = len(items_to_leave) > MAX_DISPLAY
    
    print(f"DITEMUKAN {len(items_to_leave)} {scan_type}")
    print(f"MENAMPILKAN {len(display_items)} {scan_type} PERTAMA:")
    print("=" * 60)
    print()
    
    for i, item in enumerate(display_items, 1):
        if scan_groups and item['last_post']:
            days_ago = (now - item['last_post']).days
            last_post_info = f"{days_ago} hari yang lalu ({item['last_post'].strftime('%Y-%m-%d')})"
        elif scan_groups:
            last_post_info = "NEVER POSTED"
        else:
            last_post_info = "-"
        
        print(f"{i}. {item['name']}")
        if scan_groups:
            print(f"   Members: {item['members']} | Last post: {last_post_info}")
        else:
            print(f"   Members: {item['members']}")
        print()
    
    if has_more:
        print("=" * 60)
        print(f"⚠️  Masih ada {len(items_to_leave) - MAX_DISPLAY} {scan_type} lainnya yang tidak ditampilkan")
        print(f"⚠️  Hanya {MAX_DISPLAY} pertama yang bisa diproses")
        print("=" * 60)
        print()
    
    # Input nomor yang mau dikecualikan
    print("=" * 60)
    print("KECUALIKAN NOMOR")
    print("=" * 60)
    print("Masukkan nomor yang TIDAK MAU di-leave")
    print("Format: 1,3,5-8 atau kosongkan jika mau leave semua")
    print()
    
    exclusion_input = input("Nomor yang dikecualikan: ").strip()
    excluded_numbers = parse_exclusion_input(exclusion_input, len(display_items))
    
    # Filter items yang akan di-leave (kecualikan yang dipilih)
    final_items = []
    excluded_items = []
    
    for i, item in enumerate(display_items, 1):
        if i in excluded_numbers:
            excluded_items.append(item)
        else:
            final_items.append(item)
    
    # Tampilkan summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total {scan_type} yang akan di-leave: {len(final_items)}")
    
    if excluded_items:
        print(f"Total {scan_type} yang dikecualikan: {len(excluded_items)}")
        print("\nDikecualikan:")
        for item in excluded_items:
            print(f"  - {item['name']}")
    
    if not final_items:
        print("\nTIDAK ADA YANG AKAN DI-LEAVE")
        print("=" * 60)
        return
    
    # Hitung estimasi waktu
    total_time_seconds = len(final_items) * DELAY
    estimated_finish = now + timedelta(seconds=total_time_seconds)
    
    print("\n" + "=" * 60)
    print(f"Estimasi waktu selesai: {estimated_finish.strftime('%H:%M:%S')} ({total_time_seconds // 60} menit {total_time_seconds % 60} detik)")
    print("=" * 60)
    
    # Konfirmasi
    confirmation = input("\nLanjutkan leave? (yes/no): ").strip().lower()
    
    if confirmation not in ['yes', 'y']:
        print("\nDIBATALKAN oleh user.")
        return
    
    # Proses leave
    print("\n" + "=" * 60)
    print("MEMPROSES LEAVE...")
    print("=" * 60)
    print()
    
    start_time = datetime.now()
    success_count = 0
    error_count = 0
    
    for i, item in enumerate(final_items, 1):
        try:
            print(f"[{i}/{len(final_items)}] LEAVE → {item['name']}")
            await client.delete_dialog(item['id'])
            success_count += 1
            await asyncio.sleep(DELAY)
        except Exception as e:
            print(f"[{i}/{len(final_items)}] ERROR → {item['name']} | {e}")
            error_count += 1
    
    end_time = datetime.now()
    duration = end_time - start_time
    
    print()
    print("=" * 60)
    print("SELESAI!")
    print("=" * 60)
    print(f"Waktu mulai: {start_time.strftime('%H:%M:%S')}")
    print(f"Waktu selesai: {end_time.strftime('%H:%M:%S')}")
    print(f"Total durasi: {duration.seconds // 60} menit {duration.seconds % 60} detik")
    print(f"Berhasil: {success_count} | Error: {error_count}")
    print("=" * 60)

# ======================
# RUN
# ======================
with client:
    client.loop.run_until_complete(main())