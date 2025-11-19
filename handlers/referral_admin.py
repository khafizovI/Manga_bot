"""
Referral Management Handlers for Admin Panel
"""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from config import ADMINS


router = Router()


def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    return user_id in ADMINS


@router.message(Command("referral_details"))
async def show_referral_details(message: Message):
    """Show detailed referral information for a user (admin only)"""
    if not is_admin(message.from_user.id):
        return
    
    # Extract user ID from command
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            "❌ <b>Noto'g'ri format!</b>\n\n"
            "Foydalanish: /referral_details USER_ID\n"
            "Masalan: /referral_details 123456789"
        )
        return
    
    try:
        user_id = int(parts[1])
        
        # Get referral details
        from services.referral_service import referral_service
        details = await referral_service.get_referral_details(user_id)
        
        # Format message
        text = f"👥 <b>Referal Ma'lumotlari</b>\n\n"
        text += f"🆔 Foydalanuvchi: <code>{user_id}</code>\n\n"
        
        text += f"📊 <b>Umumiy:</b>\n"
        text += f"• Jami taklif: {len(details['total_referrals'])} ta\n"
        text += f"• To'lovchi: {len(details['paying_referrals'])} ta\n"
        text += f"• Mukofotlar: {len(details['rewards'])} ta\n\n"
        
        if details['paying_referrals']:
            text += f"💰 <b>To'lovchi Takliflar:</b>\n"
            for ref in details['paying_referrals'][:10]:  # Show first 10
                username = f"@{ref['username']}" if ref['username'] else f"ID: {ref['tg_id']}"
                banned = " 🚫" if ref['is_banned'] else ""
                text += f"• {username}{banned}\n"
            
            if len(details['paying_referrals']) > 10:
                text += f"<i>... va yana {len(details['paying_referrals']) - 10} ta</i>\n"
            text += "\n"
        
        if details['rewards']:
            text += f"🎁 <b>Mukofotlar:</b>\n"
            for reward in details['rewards'][:5]:  # Show first 5
                text += (
                    f"• Milestone {reward['milestone']}: "
                    f"{reward['days_granted']} kun "
                    f"({reward['granted_at'].strftime('%Y-%m-%d')})\n"
                )
            
            if len(details['rewards']) > 5:
                text += f"<i>... va yana {len(details['rewards']) - 5} ta</i>\n"
        
        await message.answer(text)
        
    except ValueError:
        await message.answer("❌ Noto'g'ri User ID!")
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")


@router.message(Command("ban_user"))
async def ban_user_command(message: Message):
    """Ban a user (admin only)"""
    if not is_admin(message.from_user.id):
        return
    
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            "❌ <b>Noto'g'ri format!</b>\n\n"
            "Foydalanish: /ban_user USER_ID\n"
            "Masalan: /ban_user 123456789"
        )
        return
    
    try:
        user_id = int(parts[1])
        
        from services.referral_service import referral_service
        success = await referral_service.ban_user(user_id)
        
        if success:
            await message.answer(
                f"✅ <b>Foydalanuvchi bloklandi!</b>\n\n"
                f"🆔 User ID: <code>{user_id}</code>\n\n"
                f"Bu foydalanuvchining takliflari endi hisobga olinmaydi."
            )
        else:
            await message.answer("❌ Foydalanuvchi topilmadi!")
            
    except ValueError:
        await message.answer("❌ Noto'g'ri User ID!")
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")


@router.message(Command("unban_user"))
async def unban_user_command(message: Message):
    """Unban a user (admin only)"""
    if not is_admin(message.from_user.id):
        return
    
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            "❌ <b>Noto'g'ri format!</b>\n\n"
            "Foydalanish: /unban_user USER_ID\n"
            "Masalan: /unban_user 123456789"
        )
        return
    
    try:
        user_id = int(parts[1])
        
        from services.referral_service import referral_service
        success = await referral_service.unban_user(user_id)
        
        if success:
            await message.answer(
                f"✅ <b>Foydalanuvchi blokdan chiqarildi!</b>\n\n"
                f"🆔 User ID: <code>{user_id}</code>\n\n"
                f"Bu foydalanuvchining takliflari yana hisobga olinadi."
            )
        else:
            await message.answer("❌ Foydalanuvchi topilmadi!")
            
    except ValueError:
        await message.answer("❌ Noto'g'ri User ID!")
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")


@router.message(Command("top_referrers"))
async def show_top_referrers(message: Message):
    """Show top referrers (admin only)"""
    if not is_admin(message.from_user.id):
        return
    
    try:
        from services.referral_service import referral_service
        top_referrers = await referral_service.get_top_referrers(limit=15)
        
        if not top_referrers:
            await message.answer("❌ Hozircha taklif yo'q.")
            return
        
        text = "🏆 <b>Top Taklifchilar</b>\n\n"
        
        for i, (user_id, username, total_refs, paying_refs) in enumerate(top_referrers, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            username_display = f"@{username}" if username else f"ID: {user_id}"
            text += (
                f"{medal} {username_display}\n"
                f"   Jami: {total_refs} | To'lovchi: {paying_refs} 💰\n\n"
            )
        
        await message.answer(text)
        
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")


@router.message(Command("refund_payment"))
async def refund_payment_command(message: Message):
    """Mark a payment as refunded (admin only)"""
    if not is_admin(message.from_user.id):
        return
    
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer(
            "❌ <b>Noto'g'ri format!</b>\n\n"
            "Foydalanish: /refund_payment PAYMENT_ID\n"
            "Masalan: /refund_payment 123"
        )
        return
    
    try:
        payment_id = int(parts[1])
        
        from services.referral_service import referral_service
        result = await referral_service.handle_payment_refund(payment_id)
        
        if result["success"]:
            affected_text = ""
            if result["affected_users"]:
                affected_text = f"\n\n⚠️ Ta'sirlangan foydalanuvchilar: {', '.join(map(str, result['affected_users']))}"
            
            await message.answer(
                f"✅ <b>To'lov qaytarildi!</b>\n\n"
                f"💳 Payment ID: {payment_id}\n"
                f"🔄 Qaytarilgan mukofotlar: {result['rewards_revoked']}{affected_text}"
            )
        else:
            await message.answer("❌ To'lov topilmadi!")
            
    except ValueError:
        await message.answer("❌ Noto'g'ri Payment ID!")
    except Exception as e:
        await message.answer(f"❌ Xatolik: {e}")
