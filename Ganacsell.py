import tkinter as tk, json, os, requests, wikipedia
from googlesearch import search
from bs4 import BeautifulSoup

wikipedia.set_lang("ru")
USERS_FILE = "users.json"

# ==== Утилиты для пользователей ====
def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

users = load_users()

# ==== Окно регистрации/входа ====
root = tk.Tk()
root.title("Ganacsell — Вход")
root.geometry("400x300")
root.configure(bg="white")

def show_search_window():
    login_frame.pack_forget()
    root.geometry("1000x700")
    build_search_ui()

def try_register():
    uname = entry_user.get().strip()
    pwd = entry_pass.get().strip()
    if not uname or not pwd:
        lbl_msg.config(text="Введите логин и пароль", fg="red")
        return
    if uname in users:
        lbl_msg.config(text="Такой пользователь уже существует", fg="red")
        return
    email = f"{uname}@ganacsell.local"
    users[uname] = {"password": pwd, "email": email}
    save_users(users)
    lbl_msg.config(text=f"Регистрация успешна. Ваш email: {email}", fg="green")

def try_login():
    uname = entry_user.get().strip()
    pwd = entry_pass.get().strip()
    if users.get(uname, {}).get("password") == pwd:
        show_search_window()
    else:
        lbl_msg.config(text="Неверные данные", fg="red")

login_frame = tk.Frame(root, bg="white")
login_frame.pack(expand=True)

tk.Label(login_frame, text="Ganacsell", font=("Helvetica", 32, "bold"), fg="#4285F4", bg="white").pack(pady=20)
entry_user = tk.Entry(login_frame, font=("Helvetica", 14))
entry_pass = tk.Entry(login_frame, font=("Helvetica", 14), show="*")
tk.Button(login_frame, text="Вход", command=try_login).pack(pady=5)
tk.Button(login_frame, text="Регистрация", command=try_register).pack(pady=5)
entry_user.pack(pady=5)
entry_pass.pack(pady=5)
lbl_msg = tk.Label(login_frame, text="", bg="white")
lbl_msg.pack()

# ==== Пост‑вход: интерфейс поиска ====
search_frame = None
def build_search_ui():
    global search_frame, entry, text_area
    search_frame = tk.Frame(root, bg="white")
    search_frame.pack(fill=tk.BOTH, expand=True)

    logo = tk.Label(search_frame, text="Ganacsell", font=("Helvetica", 48, "bold"), fg="#4285F4", bg="white")
    logo.pack(pady=20)

    entry = tk.Entry(search_frame, font=("Helvetica", 20), width=40, relief="flat", bg="#f1f3f4", fg="black")
    entry.pack(ipady=10)
    entry.bind("<Return>", lambda e: do_search())

    tk.Button(search_frame, text="Поиск", font=("Helvetica", 14), command=do_search,
              bg="#f8f9fa", fg="black", relief="flat", activebackground="#e8eaed").pack(pady=20)

    separator = tk.Frame(root, height=2, bd=1, relief="sunken", bg="#dadce0")
    separator.pack(fill="x", padx=10, pady=(10, 0))

    text_area = tk.Text(root, wrap="word", font=("Helvetica", 14), bg="white", fg="black", relief="flat")
    text_area.pack(padx=40, pady=20, fill=tk.BOTH, expand=True)
    scrollbar = tk.Scrollbar(text_area, command=text_area.yview)
    text_area.config(yscrollcommand=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

def get_snippet(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0"
        }
        resp = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(resp.text, "html.parser")

        # Ищем первый нормальный абзац
        for p in soup.find_all("p"):
            text = p.get_text().strip()
            if len(text) > 100 and not text.startswith("Cookies") and not "advertising" in text.lower():
                return text[:300] + "..."
        return ""
    except:
        return ""


def do_search():
    q = entry.get().strip()
    text_area.delete("1.0", tk.END)
    if not q:
        return

    final_response = ""

    # 1. Wikipedia summary
    try:
        summary = wikipedia.summary(q, sentences=2)
        final_response += summary.strip() + "\n\n"
    except:
        pass

    # 2. Поиск Google + парсинг
    try:
        results = search(q, num_results=5)
        snippets_added = 0
        for url in results:
            if any(bad in url for bad in ["pinterest", "facebook", "vk.com", "instagram"]):
                continue  # пропускаем мусор

            snippet = get_snippet(url)
            if snippet and snippet not in final_response:
                final_response += snippet.strip() + "\n\n"
                snippets_added += 1
            if snippets_added >= 2:
                break
    except Exception as e:
        final_response += f"(Ошибка поиска: {e})"

    if final_response.strip():
        text_area.insert(tk.END, final_response.strip())
    else:
        text_area.insert(tk.END, "Ничего не найдено.")


# === Запуск ===
root.mainloop()
