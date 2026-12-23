import json, time, urllib.request

TOKEN = "9065060892:AAGDG70zvliuNvf56OAMM7gMEkPTYNtgNuo"
ADMIN_ID = "0930189607"

MENU = ["📅 حجز موعد", "🦷 الخدمات", "📍 العنوان والدوام", "👤 التحدث مع موظف"]
CANCEL = "❌ إلغاء"
INFO = {
    MENU[1]: "فحص، تنظيف، حشوة، تبييض",
    MENU[2]: "دمشق، المزة (مثال)\nالسبت - الخميس، 10 - 6",
}
ASK = {"name": "ما اسمك؟", "phone": "ما رقم هاتفك؟", "day": "ما الموعد المناسب؟",
       "msg": "اكتب رسالتك ورقم هاتفك:"}
sessions = {}

def api(method, **params):
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(params).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as res:
        return json.load(res)["result"]

def send(chat, text, buttons=None):
    api("sendMessage", chat_id=chat, text=text, reply_markup={
        "keyboard": buttons or [MENU[:2], MENU[2:]], "resize_keyboard": True})

def handle(chat, text):
    if text == "/id":
        send(chat, str(chat))
    elif text in ("/start", CANCEL):
        sessions.pop(chat, None)
        send(chat, "أهلاً بك في عيادة الابتسامة (نموذج تجريبي) 👋")
    elif text in INFO:
        sessions.pop(chat, None)
        send(chat, INFO[text])
    elif text in (MENU[0], MENU[3]):
        step = "name" if text == MENU[0] else "msg"
        sessions[chat] = {"step": step}
        send(chat, ASK[step], [[CANCEL]])
    elif chat in sessions:
        data = sessions[chat]
        step = data["step"]
        data[step] = text
        nxt = {"name": "phone", "phone": "day"}.get(step)
        if nxt:
            data["step"] = nxt
            send(chat, ASK[nxt], [[CANCEL]])
            return
        sessions.pop(chat)
        del data["step"]
        summary = "طلب جديد:\n" + "\n".join(data.values())
        try:
            send(ADMIN_ID, summary)
            send(chat, "تم إرسال طلبك ✅")
        except Exception:
            send(chat, "تعذر الإرسال، اتصل بالعيادة.")
    else:
        send(chat, "اختر من القائمة 👇")

offset = 0
print("البوت يعمل...")
while True:
    try:
        for u in api("getUpdates", offset=offset, timeout=50):
            offset = u["update_id"] + 1
            m = u.get("message", {})
            if "text" in m:
                handle(m["chat"]["id"], m["text"])
    except Exception as e:
        print("خطأ:", e)
        time.sleep(5)
