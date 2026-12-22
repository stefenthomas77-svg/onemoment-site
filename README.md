# One Moment Consultancy: website

Public website on GitHub Pages. No client data or keys live here.

- `data/services.json`: every service, its price, problems and solutions. Add or remove services here.
- `data/benchmarks.json`: industry averages used by the calculator.
- `src/`: page text. `assets/site.js` holds the backend address, WhatsApp number and email.
- `python3 build.py` rebuilds the `.html` files in the root. Do not edit those by hand.

Visitor path: any page, then `snapshot.html` (free report form), then `book.html` (free cash scan).
`snapshot.html#about=…&turnover=…&software=…` fills in the form from the calculator, quiz or a service.
Submissions go to a Google Sheet through Apps Script. Keep the endpoint and the submitted field names unchanged.
