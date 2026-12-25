from datetime import datetime, timedelta
import asyncio

from telethon import TelegramClient
from telethon.tl.functions.contacts import BlockRequest
from telethon.tl.functions.messages import DeleteHistoryRequest, GetFullChatRequest
from telethon.tl.types import Chat, Channel, ChatParticipantsForbidden

# ======================
# ISI DATA KAMU
# ======================
api_id = 34944984  # YOUR API ID HERE
api_hash = "2f49f6068da90971455dedf084480a7d"
SESSION_NAME = "userbot_session"

# ======================
# KONFIGURASI
# ======================
DAYS = 30
MEMBER_LIMIT = 300
SCAN_LIMIT = 500
DELAY = 5
MAX_DISPLAY = 30  # Maksimal item yang ditampilkan per sesi

# Keyword untuk di-skip (lowercase)
SKIP_KEYWORDS = ['urgent', 'important', 'family']

# ID resmi Telegram Service Notifications (dilindungi agar tidak terhapus)
TELEGRAM_SERVICE_ID = 777000

# Otomatis block bot saat menghapus chat bot (setara "Stop and block bot")
BLOCK_BOT_ON_DELETE = True

client = TelegramClient(SESSION_NAME, api_id, api_hash)


# ======================
# FUNCTION
# ======================
async def last_message_by_me(chat_id):
    """Return the timestamp of the most recent outgoing message in a chat."""
    async for msg in client.iter_messages(chat_id, limit=SCAN_LIMIT):
        if msg.out:
            return msg.date
    return None


async def get_member_count(entity):
    """Get member count for both Chat and Channel types."""
    try:
        if isinstance(entity, Chat):
            full_chat = await client(GetFullChatRequest(entity.id))
            participants = full_chat.full_chat.participants

            if isinstance(participants, ChatParticipantsForbidden):
                return participants.count if hasattr(participants, 'count') else 0

            if hasattr(participants, 'participants'):
                return len(participants.participants)
            return 0

        if isinstance(entity, Channel):
            return entity.participants_count or 0
    except Exception as e:
        print(f"  Error getting member count: {e}")
        return 0
    return 0


def parse_number_selection(user_input, max_number, allow_all=False):
    """Parse input like '1,3,5-8' (or 'all' if allowed) into a set of valid 1-based indices."""
    selected = set()
    cleaned = user_input.strip().lower()

    if not cleaned or max_number <= 0:
        return selected

    if allow_all and cleaned == 'all':
        return set(range(1, max_number + 1))

    for part in cleaned.split(','):
        part = part.strip()
        if not part:
            continue

        if '-' in part:
            try:
                start_str, end_str = part.split('-', 1)
                start, end = int(start_str), int(end_str)
                if start > end:
                    continue
                for num in range(start, end + 1):
                    if 1 <= num <= max_number:
                        selected.add(num)
            except ValueError:
                pass
        else:
            try:
                num = int(part)
                if 1 <= num <= max_number:
                    selected.add(num)
            except ValueError:
                pass

    return selected


def should_skip_by_keyword(name):
    """Return True if the dialog name contains any configured skip keyword."""
    name_lower = (name or "").lower()
    return any(keyword in name_lower for keyword in SKIP_KEYWORDS)


def classify_dialog(dialog):
    """Classify a Telethon dialog into (type_label, display_name, detail_tag, is_deleted)."""
    entity = dialog.entity
    if dialog.is_group:
        members = getattr(entity, 'participants_count', None)
        detail = f"Members: {members}" if members else "Grup"
        return "GRUP", dialog.name or "Unknown Group", detail, False

    if dialog.is_channel:
        members = getattr(entity, 'participants_count', None)
        detail = f"Members: {members}" if members else "Channel"
        return "CHANNEL", dialog.name or "Unknown Channel", detail, False

    is_deleted = bool(getattr(entity, 'deleted', False))
    is_bot = bool(getattr(entity, 'bot', False))
    username = getattr(entity, 'username', None)

    if is_deleted:
        return "DELETED", dialog.name or "Deleted Account", "Deleted Account", True
    if is_bot:
        detail = f"@{username}" if username else "Bot"
        return "BOT", dialog.name or detail, detail, False

    detail = f"@{username}" if username else "Private Chat"
    return "PRIVATE", dialog.name or "Unknown User", detail, False


async def scan_groups_or_channels(scan_groups, now):
    """Scan groups or channels matching the inactivity/admin/keyword rules."""
    items = []
    async for dialog in client.iter_dialogs():
        if scan_groups:
            if not dialog.is_group:
                continue
        else:
            if not dialog.is_channel or dialog.is_group:
                continue

        if hasattr(dialog.entity, 'admin_rights') and dialog.entity.admin_rights is not None:
            continue

        if should_skip_by_keyword(dialog.name):
            continue

        try:
            members = await get_member_count(dialog.entity)

            if scan_groups and members <= MEMBER_LIMIT:
                continue

            if scan_groups:
                last_my_msg = await last_message_by_me(dialog.id)
                if last_my_msg and last_my_msg > now - timedelta(days=DAYS):
                    continue
            else:
                last_my_msg = None

            items.append({
                'id': dialog.id,
                'name': dialog.name,
                'members': members,
                'last_post': last_my_msg,
            })
        except Exception:
            pass

    return items


async def scan_all_chats(only_deleted=False):
    """Scan all dialogs (groups, channels, private chats, bots) or only deleted accounts."""
    items = []
    async for dialog in client.iter_dialogs():
        entity = dialog.entity
        if getattr(entity, 'is_self', False) or dialog.id == TELEGRAM_SERVICE_ID:
            continue

        type_label, display_name, detail_tag, is_deleted = classify_dialog(dialog)

        if only_deleted:
            if not (dialog.is_user and is_deleted):
                continue
        elif should_skip_by_keyword(dialog.name):
            continue

        items.append({
            'id': dialog.id,
            'name': display_name,
            'type_label': type_label,
            'type_tag': detail_tag,
            'is_deleted': is_deleted,
            'last_date': dialog.date,
        })

    return items


def display_scan_results(items, scan_type, mode, now):
    """Display scanned items up to MAX_DISPLAY and return the displayed slice."""
    print("\n" + "=" * 60)
    if not items:
        print(f"TIDAK ADA {scan_type} YANG MEMENUHI KRITERIA")
        print("=" * 60)
        return []

    display_items = items[:MAX_DISPLAY]
    has_more = len(items) > MAX_DISPLAY

    print(f"DITEMUKAN {len(items)} {scan_type}")
    print(f"MENAMPILKAN {len(display_items)} {scan_type} PERTAMA:")
    print("=" * 60)
    print()

    for i, item in enumerate(display_items, 1):
        prefix = f"[{item['type_label']}] " if 'type_label' in item else ""
        print(f"{i}. {prefix}{item['name']}")
        if mode == '1':
            if item['last_post']:
                days_ago = (now - item['last_post']).days
                last_post_info = f"{days_ago} hari yang lalu ({item['last_post'].strftime('%Y-%m-%d')})"
            else:
                last_post_info = "NEVER POSTED"
            print(f"   Members: {item['members']} | Last post: {last_post_info}")
        elif mode == '2':
            print(f"   Members: {item['members']}")
        else:
            last_date = item['last_date']
            if last_date:
                days_ago = (now - last_date).days
                date_info = f"{days_ago} hari yang lalu ({last_date.strftime('%Y-%m-%d')})"
            else:
                date_info = "-"
            print(f"   Info: {item['type_tag']} | Chat terakhir: {date_info}")
        print()

    if has_more:
        print("=" * 60)
        print(f"Masih ada {len(items) - MAX_DISPLAY} {scan_type} lainnya yang tidak ditampilkan")
        print(f"Hanya {MAX_DISPLAY} pertama yang bisa diproses")
        print("=" * 60)
        print()

    return display_items


def select_items_to_process(display_items, mode, scan_type):
    """Select items to process based on mode (exclude for 1/2, include for 3, all for 4)."""
    if mode in ('1', '2'):
        print("=" * 60)
        print("KECUALIKAN NOMOR")
        print("=" * 60)
        print("Masukkan nomor yang TIDAK MAU di-leave")
        print("Format: 1,3,5-8 atau kosongkan jika mau leave semua")
        print()

        exclusion_input = input("Nomor yang dikecualikan: ").strip()
        excluded_numbers = parse_number_selection(exclusion_input, len(display_items))

        final_items = []
        excluded_items = []
        for i, item in enumerate(display_items, 1):
            if i in excluded_numbers:
                excluded_items.append(item)
            else:
                final_items.append(item)
        return final_items, excluded_items

    if mode == '3':
        print("=" * 60)
        print("PILIH CHAT YANG MAU DIHAPUS")
        print("=" * 60)
        print("Masukkan nomor chat yang INGIN dihapus")
        print("Format: 1,3,5-8 | ketik 'all' untuk semua | kosongkan untuk batal")
        print()

        selection_input = input("Nomor yang mau dihapus: ").strip()
        selected_numbers = parse_number_selection(
            selection_input,
            len(display_items),
            allow_all=True,
        )

        final_items = [
            item for i, item in enumerate(display_items, 1) if i in selected_numbers
        ]
        return final_items, []

    # Mode 4: Auto hapus deleted account (semua item yang ditemukan)
    return list(display_items), []


async def delete_dialog_thoroughly(item):
    """Leave a group/channel or delete full private/bot chat history until offset == 0."""
    type_label = item.get('type_label')
    if type_label in (None, 'GRUP', 'CHANNEL'):
        await client.delete_dialog(item['id'])
        return

    input_peer = await client.get_input_entity(item['id'])
    if type_label == 'BOT' and BLOCK_BOT_ON_DELETE:
        await client(BlockRequest(input_peer))

    while True:
        result = await client(DeleteHistoryRequest(
            peer=input_peer,
            max_id=0,
            just_clear=False,
            revoke=False,
        ))
        if not getattr(result, 'offset', 0):
            break
        await asyncio.sleep(0.5)


async def execute_dialog_deletion(final_items, action_label):
    """Delete/leave each dialog in final_items with rate-limit delay."""
    print("\n" + "=" * 60)
    print(f"MEMPROSES {action_label}...")
    print("=" * 60)
    print()

    start_time = datetime.now()
    success_count = 0
    error_count = 0

    for i, item in enumerate(final_items, 1):
        try:
            print(f"[{i}/{len(final_items)}] {action_label} -> {item['name']}")
            await delete_dialog_thoroughly(item)
            success_count += 1
            await asyncio.sleep(DELAY)
        except Exception as e:
            print(f"[{i}/{len(final_items)}] ERROR -> {item['name']} | {e}")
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
# MAIN
# ======================
async def main():
    await client.start()
    now = datetime.now().astimezone()

    print("=" * 60)
    print("TELEGRAM CLEANER & LEAVE BOT")
    print("=" * 60)
    print()
    print("Pilih mode:")
    print("1. Scan GRUP (Filter inaktif & >300 member, Leave)")
    print("2. Scan CHANNEL (Non-admin, Leave)")
    print("3. Scan SEMUA CHAT (Grup, Channel, Private, Bot — Pilih & Hapus/Leave)")
    print("4. Auto Hapus DELETED ACCOUNT")
    print()

    mode = input("Pilih (1/2/3/4): ").strip()
    mode_config = {
        '1': ("GRUP", "LEAVE", "di-leave"),
        '2': ("CHANNEL", "LEAVE", "di-leave"),
        '3': ("SEMUA CHAT", "HAPUS CHAT", "dihapus"),
        '4': ("DELETED ACCOUNT", "HAPUS DELETED ACCOUNT", "dihapus"),
    }

    if mode not in mode_config:
        print("\nPilihan tidak valid!")
        return

    scan_type, action_label, action_verb = mode_config[mode]

    print("\n" + "=" * 60)
    print(f"SCANNING {scan_type}...")
    print("=" * 60)

    if mode in ('1', '2'):
        items = await scan_groups_or_channels(scan_groups=(mode == '1'), now=now)
    elif mode == '3':
        items = await scan_all_chats(only_deleted=False)
    else:
        items = await scan_all_chats(only_deleted=True)

    display_items = display_scan_results(items, scan_type, mode, now)
    if not display_items:
        return

    final_items, excluded_items = select_items_to_process(display_items, mode, scan_type)

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total {scan_type} yang akan {action_verb}: {len(final_items)}")

    if excluded_items:
        print(f"Total {scan_type} yang dikecualikan: {len(excluded_items)}")
        print("\nDikecualikan:")
        for item in excluded_items:
            print(f"  - {item['name']}")

    if not final_items:
        print(f"\nTIDAK ADA YANG AKAN {action_verb.upper()}")
        print("=" * 60)
        return

    total_time_seconds = len(final_items) * DELAY
    estimated_finish = now + timedelta(seconds=total_time_seconds)

    print("\n" + "=" * 60)
    print(
        f"Estimasi waktu selesai: {estimated_finish.strftime('%H:%M:%S')} "
        f"({total_time_seconds // 60} menit {total_time_seconds % 60} detik)"
    )
    print("=" * 60)

    confirmation = input(f"\nLanjutkan {action_verb}? (yes/no): ").strip().lower()
    if confirmation not in ['yes', 'y']:
        print("\nDIBATALKAN oleh user.")
        return

    await execute_dialog_deletion(final_items, action_label)


# ======================
# RUN
# ======================
if __name__ == "__main__":
    with client:
        client.loop.run_until_complete(main())
