import os
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 8984700753

logging.basicConfig(level=logging.INFO)

PRODUCTS = {
    "1": "Цифровой товар №1",
    "2": "Цифровой товар №2",
    "3": "Цифровой товар №3"
}


def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛍️ Каталог", callback_data="catalog")],
        [InlineKeyboardButton("📦 Мои заказы", callback_data="orders")],
        [InlineKeyboardButton("🎫 Поддержка", callback_data="support")]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🖤 ZEROFIZ SHOP\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🥇 Добро пожаловать!\n"
        "Премиальный магазин цифровых товаров.\n\n"
        "Выберите нужный раздел:"
    )
    await update.message.reply_text(text, reply_markup=menu())


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "catalog":
        keyboard = [
            [InlineKeyboardButton(
                name,
                callback_data=f"product_{key}"
            )]
            for key, name in PRODUCTS.items()
        ]

        await query.edit_message_text(
            "🛍️ КАТАЛОГ ZEROFIZ SHOP",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data.startswith("product_"):
        product_id = query.data.replace("product_", "")
        product = PRODUCTS.get(product_id)

        if product:
            context.user_data["product"] = product

            await query.edit_message_text(
                f"🥇 {product}\n\n"
                "Для оформления заявки напишите /order"
            )

    elif query.data == "orders":
        await query.edit_message_text(
            "📦 История заказов пока пуста.",
            reply_markup=menu()
        )

    elif query.data == "support":
        await query.edit_message_text(
            "🎫 Для помощи напишите администратору."
        )


async def order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    product = context.user_data.get("product")

    if not product:
        await update.message.reply_text(
            "Сначала выберите товар в каталоге."
        )
        return

    user = update.effective_user

    await context.bot.send_message(
        ADMIN_ID,
        f"📦 НОВАЯ ЗАЯВКА\n\n"
        f"Товар: {product}\n"
        f"Покупатель: {user.full_name}\n"
        f"Username: @{user.username or 'нет'}\n"
        f"ID: {user.id}"
    )

    await update.message.reply_text(
        "✅ Заявка отправлена администратору!\n"
        "Ожидайте ответа."
    )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не задан")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("order", order))
    app.add_handler(CallbackQueryHandler(buttons))

    print("ZEROFIZ SHOP запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
