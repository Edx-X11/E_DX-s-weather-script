# Contributing

Contributions are welcome: bug reports, ideas, translations, new places, fixes and features. The project is GPL-3.0, so anything you contribute is shared under the same licence.

The short version is in [CONTRIBUTING.md](https://github.com/Edx-X11/E_DX-s-weather-script/blob/main/CONTRIBUTING.md). This page has more detail.

---

## Reporting a bug

Open an [issue](https://github.com/Edx-X11/E_DX-s-weather-script/issues) and include:
- **Which part:** VRChat board, Windows app, Edge-window app, Linux terminal or classic checker
- **Version:** release number, or the VCC package version
- **What you did, what you expected, and what happened**
- **The exact message** if you got one, for example the text of the "something went missing" box or the board's status line
- **For Unity:** your Unity and Worlds SDK versions, and any `[EDX Assets]` lines in the Console
- **A screenshot** if it's visual

**Security problems:** please don't post the details publicly. See [Security and Privacy](Security-and-Privacy#reporting-a-security-problem).

---

## Making a change

1. **Fork** the repo and make a branch.
2. Make your change.
3. **Build and check everything:**
   ```bash
   python3 vrchat/build.py all
   ```
   If you changed the Windows app, also build and test it ([how](Building-the-Windows-App#test-your-build)), or let GitHub do it on your pull request.
4. **Add a line to `CHANGELOG.md`** under the next version.
5. Open a **pull request** that says what changed and why. GitHub builds and tests it automatically, and all checks should be green.

## House rules

- **Keep the boards the same.** The VRChat board, both Windows apps and the terminal app should look and behave alike. If you change one, change the others or say why not.
- **UdonSharp has limits.** No `List<T>`, `try/catch`, LINQ or `static` fields. Public methods that only local code calls start with `_`. Test in ClientSim and, if you can, in VRChat.
- **Unity 2022.3.22f1 only.** Never upgrade the Unity project files.
- **Treat incoming data as hostile.** Keep the text cleaning, number ranges and fixed weather types in every app.
- **Edited `desktop-app/index.html`?** Run `python3 vrchat/build.py windows` so the security fingerprints match. The **check** step fails otherwise.
- **No new dependencies** for the board, the terminal app or the data script without a very good reason. They're meant to need nothing.
- **Keep the credit.** "Weather data by Open-Meteo.com" stays visible next to the data.
- **Plain, friendly wording** in anything users read.

## Ideas welcome

- **Translations** of the board text
- **More weather details,** such as UV, rain chance or sunrise and sunset (in every app)
- **Quest/Android testing** of the VRChat board, which hasn't been tried yet
- **More board layouts or sizes**
