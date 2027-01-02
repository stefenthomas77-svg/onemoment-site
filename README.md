# One Moment Consultancy: website

Public website on GitHub Pages. No client data or keys live here.

- `data/services.json`: every service, its fees (excluding GST), problems and solutions. Add or remove services here. `over` is the routine work the service takes over; never write that it replaces the accountant.
- `data/plans.json`: the four monthly plans. `data/industries.json`: the pages for each kind of business.
- `data/benchmarks.json`: industry averages used by the calculator.
- `src/`: page text. `assets/site.js` holds the backend address, WhatsApp number and email.
- `python3 build.py dist` writes only the visitor-facing files into `dist/`, for a host connected to a private repository.
- `python3 build.py` rebuilds the `.html` files in the root. Do not edit those by hand.

`PACK` in `build.py`: set to `True` when the free pack (report, action kit, Excel tool) is live behind the form.

`plans.html` is the plan builder. `assets/plan.js` works out the bill (cheapest mix of plan and services, never a plan meant for a smaller turnover) and what is paid when. Nothing is charged or stored: the chosen plan goes to `book.html` after the `#` and into the visitor's own WhatsApp or email message.
`plans.html#control` starts from a plan, `plans.html#add-<service id>` adds a service.

Visitor path: any page, then `snapshot.html` (the form for the two free reports: answers in `src/snapshot.html`, promised times and the list of industries at the top of `build.py`), then `book.html` (free cash scan).
`snapshot.html#industry=…&about=…&software=…` fills in the form from the calculator, quiz or a service.
Submissions go to a Google Sheet through Apps Script. Keep the endpoint and the submitted field names unchanged.
