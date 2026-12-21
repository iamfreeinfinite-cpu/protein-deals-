Protein 30+ server setup (GitHub does the work, free)

What you need

1. A free GitHub account. Whoever owns it owns the project. If the client will own it, create the repo in the client's account.
2. A Gmail that SENDS the alerts. It needs 2-step verification ON.
3. TinyFish key and Gemini key.

Gmail App Password (not your normal password)

An App Password is a 16-character code Google makes for one app. Your real password stays private.

1. Open the sender Gmail account, go to myaccount.google.com, Security.
2. Make sure 2-Step Verification is ON.
3. Search "App passwords", create one named "protein", copy the 16 characters (no spaces).
4. Paste it only into the GitHub secret below. Never send it in a chat.
The Gmail that RECEIVES alerts can be any address. You set it on the website.

Steps

1. github.com, press + at top right, New repository. Name: protein-30. Choose Public (Actions minutes are free for public repos, and the website can read the data). Create.
2. Press "uploading an existing file". Drag in index.html, config.json, scan.py, README.md and the data folder. Commit changes.
3. Add file, Create new file. In the name box type .github/workflows/scan.yml (typing / makes the folders). Paste the contents of scan.yml. Commit.
4. Settings, Secrets and variables, Actions, New repository secret. Add:
TINYFISH_API_KEY, GEMINI_API_KEY, GMAIL_USER (sender Gmail address), GMAIL_APP_PASSWORD (16 characters).
Optional: TG_TOKEN, TG_CHAT for Telegram.
5. Settings, Actions, General, Workflow permissions: choose Read and write, Save.
6. Settings, Pages: Source "Deploy from a branch", branch main, folder / (root), Save. In about a minute your site is at https://YOURNAME.github.io/protein-30/
7. Actions tab, choose "scan", Run workflow. Wait 2 minutes. The first results appear.
8. Open your site. Keys & alerts: type GitHub owner and repo. For the token: GitHub, Settings, Developer settings, Personal access tokens, Fine-grained, pick only this repo, permissions Contents: Read and write, and Actions: Read and write. Paste it. The token stays in your browser only.
9. Choose products, stores, brands, "Check every" time, and the email to send alerts to. Press "Save settings to server".

Netlify (optional, you do not need it)

GitHub Pages already hosts the site. If you still want Netlify: open app.netlify.com/drop, drag index.html in. Then open the Netlify link, Keys & alerts, enter GitHub owner and repo. It reads the data from your public repo.

Good to know

• Keys: the server reads keys only from GitHub Secrets. Keys typed in the website work only for "scan in this browser" while the page is open.
• The server wakes every 15 minutes and scans only when your chosen time has passed. GitHub can delay scheduled runs, so 15 and 30 minute schedules may run a bit late.
• Public repo means anyone can see config.json and the deals. Keys and the App Password stay hidden in Secrets.
• Alerts are sent only for new deals or lower prices, so you will not get the same email every scan.# protein-deals-