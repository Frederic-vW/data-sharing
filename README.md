# Data sharing: notebook → Power Automate → Excel

A minimal example of a browser notebook that writes to and reads from a shared Excel
spreadsheet. Each run generates two parameters, a random string and a random integer, and
uploads them in one request. The flow writes one row per parameter
(`group | parameter | data | timestamp`), and the notebook can read the whole table back.

```
JupyterLite notebook (browser)  ──POST JSON──▶  Power Automate flow  ──▶  Excel table in OneDrive
            ◀────────────── JSON reply (ok / rows) ──────────────
```

- **Notebook:** [`content/data-sharing.ipynb`](content/data-sharing.ipynb). It runs in
  [JupyterLite](https://jupyterlite.readthedocs.io/), so users need only a browser.
- **Flow:** an HTTP-triggered Power Automate flow. It writes to Excel with its owner's
  account, so users need no Microsoft sign-in and no access to the file. Set it up with
  [`POWER_AUTOMATE_SETUP.md`](POWER_AUTOMATE_SETUP.md).
- **Spreadsheet:** [`data-sharing-template.xlsx`](data-sharing-template.xlsx) is an empty
  template with the table `Data`. The live copy belongs in OneDrive, not in this repo.

Live site (after deploying):
https://Frederic-vW.github.io/data-sharing/lab/index.html?path=data-sharing.ipynb

## Setup

1. **Spreadsheet and flow:** follow [`POWER_AUTOMATE_SETUP.md`](POWER_AUTOMATE_SETUP.md)
   and copy the flow's HTTP URL.
2. **Notebook:** paste the URL into `FLOW_URL` in the notebook's Settings cell. If you
   changed the token in the flow, change `TOKEN` to match.
3. **GitHub repository:** create a repository named `data-sharing` and upload this
   folder's files, keeping the folder structure:
   - `.github/workflows/deploy.yml`
   - `content/data-sharing.ipynb`
   - `requirements.txt`, `README.md`, `POWER_AUTOMATE_SETUP.md`, `.gitignore`,
     `data-sharing-template.xlsx`

   Don't upload a live `data-sharing.xlsx`.

   If the web upload drops the `.github` folder, create the workflow by hand: choose
   **Add file → Create new file**, name it `.github/workflows/deploy.yml`, and paste in
   the file's contents.
4. **GitHub Pages:** in the repository's **Settings → Pages**, set **Source** to
   **GitHub Actions**.
5. **Deploy:** every commit to `main` builds and deploys the site (see the **Actions**
   tab). The notebook then opens at the live-site link above.

If the site still shows an old version of the notebook, JupyterLite has a copy saved in
your browser. Open the link in a private window, or delete the notebook in JupyterLite's
file browser and reload the page.

## Local build (optional)

```bash
pip install -r requirements.txt
jupyter lite build --contents content --output-dir _output
jupyter lite serve --output-dir _output
```
