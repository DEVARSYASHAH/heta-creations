# Updating the doormat catalog

## Add a design

1. Copy the design photo into `catalog/photos/`.
2. Open `products.xlsx` in Excel and add a row to the **Products** sheet.
3. Enter a unique lowercase `Slug` using hyphens, for example `blue-floral-mat`.
4. Enter the photo's exact filename in `Photo filename`, such as `blue-floral-mat.jpg`.
5. Fill in every column. `Available` must be `Yes` or `No`; `Price (INR)` must be a whole number.
6. Save the workbook. Supported photo formats are JPG, JPEG, PNG, and WebP.

The photo filename must match a file in `catalog/photos/`. Keep existing slugs unchanged if you want existing design links to keep working.

To add Hetali's portrait to the About page, save it as `catalog/photos/hetali-shah.jpg`.

## Publish changes on Vercel

1. Push the whole project to a GitHub repository.
2. In Vercel, choose **Add New Project** and import that repository.
3. Before the first deployment, add `FASTHTML_SECRET_KEY`, `CONTACT_EMAIL`, and `WHATSAPP_NUMBER` in the Vercel project's Environment Variables. Keep contact details out of the repository.
4. Deploy. Later, commit and push the saved workbook and photos; Vercel will deploy the updated catalog.

The workbook and photos are part of each deployment, so editing them locally does not update the live site by itself. This spreadsheet workflow does not create an online admin page.

Generate a private value locally with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Do not commit that value to the repository.
