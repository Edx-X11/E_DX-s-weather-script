# Contributing to E_DX's Weather Script

Thanks for helping! This is an open-source project under the [GNU GPL v3.0](LICENSE). By sending a contribution, you agree it's released under the same licence.

## Ways to help

- **Report a bug:** open an issue. Say which part (VRChat board, Windows app, Linux terminal app or classic checker), what you did, and what happened. For Unity problems, include your Unity and Worlds SDK versions. Screenshots help.
- **Suggest a feature:** open an issue describing what you'd like and why.
- **Send code:** fork the repo, make a branch and open a pull request.

## Ground rules

- **Keep the boards the same.** The Unity board, Windows app and terminal app share one layout, set of places and data format. A change to one usually belongs in all three.
- **VRChat:** target **Unity 2022.3.22f1** and **Worlds SDK 3.10.4+**. UdonSharp code must follow Udon's limits: no `List<T>`, no `try/catch`, no LINQ at runtime, and local-only `public` methods start with `_`.
- **Never trust network data.** Clean text and range-check numbers, as the existing `clean`/`num` helpers do. Never put remote text into HTML or a terminal without cleaning it first.
- **No secrets in the repo.** API keys go in repository secrets or `api_key.txt`, which is git-ignored.
- **Before you push,** run:
  ```bash
  python3 vrchat/build.py all
  ```
  It rebuilds every target and refreshes the Windows app's security fingerprints.
- **Credit Open-Meteo:** keep the "Weather data by Open-Meteo.com" credit next to the data (CC BY 4.0).

## Security issues

Please don't post working exploits publicly. Open an issue that says you found a security problem, without the details, or message E_DX on Discord (**E_DX**).
