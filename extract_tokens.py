"""
Twitter (X) Bulk Auth-Token Extractor (With Auto-Skip for Rate-Limited Accounts)
Developer - Anshu Kunte
Telegram - @KING_Official_1
"""

import time
from pathlib import Path
from playwright.sync_api import sync_playwright

INPUT_FILE = "usernames_emails.txt"
OUTPUT_FILE = "accounts_with_tokens.txt"

def load_accounts():
    p = Path(INPUT_FILE)
    if not p.exists():
        print(f"❌ '{INPUT_FILE}' file nahi mili! File ka naam 'usernames_emails.txt' rakhein.")
        return []
    accounts = []
    with open(p, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [x.strip() for x in (line.split(":") if ":" in line else line.split(","))]
            if len(parts) >= 3:
                uname = parts[0].lstrip("@").strip()
                email = parts[1].strip() if "@" in parts[1] else (parts[2].strip() if "@" in parts[2] else "")
                pwd = parts[2].strip() if email == parts[1].strip() else parts[1].strip()
                accounts.append({"username": uname, "email": email, "password": pwd})
    return accounts

def run():
    accounts = load_accounts()
    if not accounts:
        print("Koi accounts nahi mile.")
        return

    print(f"🚀 Total {len(accounts)} accounts load ho gaye! Auto extraction shuru ho raha hai...\n")
    done_users = set()
    if Path(OUTPUT_FILE).exists():
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            for l in f:
                if ":" in l:
                    done_users.add(l.split(":")[0].strip().lstrip("@"))

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )

        for i, acc in enumerate(accounts):
            uname = acc["username"]
            if uname in done_users:
                print(f"[{i+1}/{len(accounts)}] @{uname} (Already Done, Skipped)")
                continue

            print(f"\n[{i+1}/{len(accounts)}] 🔄 Logging in: @{uname}...")
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            auth_token = None

            try:
                page.goto("https://x.com/i/flow/login", timeout=45000)
                time.sleep(3)

                # Step 1: Universal Input typing
                u_input = page.locator('input:not([type="hidden"])').first
                u_input.wait_for(state="visible", timeout=20000)
                u_input.click()
                time.sleep(0.5)
                u_input.press_sequentially(uname, delay=40)
                print(f"   ✍️ Username typed: {uname}")
                time.sleep(1)

                # Step 2: Submit with Enter & bottom Continue
                u_input.press("Enter")
                time.sleep(1.5)
                try:
                    cont_buttons = page.locator('button:has-text("Continue"), button:has-text("Next")')
                    if cont_buttons.count() > 0:
                        cont_buttons.last.click(timeout=1500)
                except Exception:
                    pass
                time.sleep(2.5)

                # 🛑 Check: Agar Twitter ne is account par 'temporarily limited' lagaya ho
                limit_msg = page.locator('text="temporarily limited", text="Please try again later"')
                if limit_msg.count() > 0 and limit_msg.first.is_visible():
                    print(f"   ⚠️ Twitter ne @{uname} par cooldown lagaya hai! Skipping to next account...")
                    context.close()
                    time.sleep(1.5)
                    continue

                # Step 3: Password dalein
                pwd_input = page.locator('input[type="password"]').first
                pwd_input.wait_for(state="visible", timeout=12000)
                pwd_input.click()
                time.sleep(0.5)
                pwd_input.press_sequentially(acc["password"], delay=40)
                print("   ✍️ Password typed...")
                time.sleep(1)

                # Step 4: Login submit karein
                pwd_input.press("Enter")
                time.sleep(1.5)
                try:
                    login_buttons = page.locator('button:has-text("Log in"), button:has-text("Continue")')
                    if login_buttons.count() > 0:
                        login_buttons.last.click(timeout=1500)
                except Exception:
                    pass

                # Step 5: Wait for home page
                print("   ⏳ Login verification wait...")
                page.wait_for_url(lambda u: "home" in u or ("x.com" in u and "login" not in u and "onboarding" not in u), timeout=30000)
                time.sleep(3)

                # Step 6: Extract auth_token cookie
                for c in context.cookies():
                    if c["name"] == "auth_token":
                        auth_token = c["value"]
                        break

                if auth_token:
                    print(f"   ✅ [SUCCESS] Token Mil Gaya: {auth_token[:12]}...")
                    with open(OUTPUT_FILE, "a", encoding="utf-8") as out_f:
                        out_f.write(f"{uname}:{acc['email']}:{acc['password']}:{auth_token}\n")
                else:
                    print(f"   ⚠️ Login hua par auth_token nahi mila.")

            except Exception as e:
                print(f"   ❌ Skip: {e}")
            finally:
                try:
                    context.close()
                except Exception:
                    pass
                time.sleep(2)

        browser.close()
    print("\n==================================================")
    print("🎉 Sabhi tokens 'accounts_with_tokens.txt' me save ho gaye!")
    print("==================================================")

if __name__ == "__main__":
    run()
