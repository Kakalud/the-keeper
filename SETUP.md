# Putting The Keeper online

Players never sign in. Each one opens their own link, plays once, and can come back with the same link to where they stopped.
Two free pieces do this, and only you set them up, once:

1. **GitHub Pages** serves the page.
2. **A Firebase Realtime Database** holds everyone's runs, so the board, the shared stats and the trophies work.

Until the database is connected the game still works, but each player sees only their own run.

## 1. GitHub Pages (about 2 minutes)

The site is the `gh-pages` branch, which holds only `index.html`. `tools/deploy-pages.sh` refreshes it after every change.

1. Free GitHub accounts serve Pages only from **public** repositories. Either make `Kakalud/the-keeper` public
   (Settings → General → Danger zone → Change visibility), or keep it private with GitHub Pro.
   Public means anyone can read the code, the story files and the commit history.
2. Settings → Pages → Build and deployment → Source: **Deploy from a branch** → Branch: **gh-pages**, folder **/ (root)** → Save.
3. After a minute the game is at **https://kakalud.github.io/the-keeper/**.

## 2. The shared database (about 5 minutes)

1. Go to https://console.firebase.google.com and sign in with your Google account. **Create a project** (any name,
   for example `the-keeper`); Google Analytics can be off. The free Spark plan needs no card.
2. In the project: **Build → Realtime Database → Create database**. Pick a location near your players
   (e.g. Belgium, `europe-west1`), then **Start in locked mode**.
3. Open the **Rules** tab, replace everything with the rules below, and press **Publish**.
4. On the **Data** tab, copy the database address at the top. It looks like
   `https://the-keeper-xxxxx-default-rtdb.europe-west1.firebasedatabase.app`.
5. Give that address to Claude (or paste it into `const SHARED_DB=''` in `index.html`), then deploy again.

```json
{
  "rules": {
    "keepers": { ".read": true, "$id": { ".write": true } },
    "invites": { ".read": true, "$id": { ".write": "!data.exists()" } },
    "config":  { ".read": true, ".write": true },
    "artimg":  { ".read": true, ".write": true }
  }
}
```

There are no accounts, so these rules trust whoever has the page. That suits a game among friends: someone who digs into
the page's code could change the stored runs. Invites can be created but never overwritten.

## 3. Your links

`owner-links.local.md` (on your computer only, never committed) holds your owner link and the eight player links. Replace
`SITE` with the address from step 1.

- **Your owner link** (`…#owner-…`): open it once. That browser remembers you, the key disappears from the address bar,
  and the title screen shows **Open the Art Desk**. The Art Desk's **Invite links** list every player's link with a
  **Copy link** button and where each player is (not started, on watch, finished). **Add a keeper** makes a new link;
  **Clear run** (two clicks) deletes a player's run so their link starts over.
- **Owner summary** (button on the title, only in your browser): who finished, who is playing, who has not started, last seen and time played, Copy link / Copy message for each player, Clear run, Add a keeper, your test run, and links to the site, the code, GitHub Pages and the Firebase console.
- **Player links** (`…#misiu-…`): send one to each player. Misiu, Szymon, Jacek, Bartek, Madzia and Wojtek (you) are the main players;
  Dawid, Jurek and Tate are extras for later.
- Without a link the page only shows **By invitation only**. Players see the board only after their own fifth night.
- Playing from your owner browser without a player link is a **test run**: it never shows on the board or counts for trophies.

If the owner link is lost, every player link has to be made again (Claude can do that).

## What players get

- One watch each: five nights, resumable on any device with the same link. A browser that has started one watch cannot
  switch to another player's link.
- **See who kept the watch** shows how each keeper's run ended and who chose what. Once five keepers have finished all
  five nights, it also shows the **trophies** (Fastest Fingers, The Long Stare, Quickest Thinker, Didn't Read a Word,
  Brutal Tyrant, Softest Heart, Monster Hater, Bravest, Least Decisive) and each keeper's numbers. Players can come back
  to it any time.
