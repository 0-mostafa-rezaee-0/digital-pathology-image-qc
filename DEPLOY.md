# Deploy the web demo on Vercel

The demo is static: no build, no server, no database, no keys. Deployed at https://digital-pathology-image-qc.vercel.app.

2. On Vercel, choose **Add New > Project** and import the repository.
3. Set these before you press Deploy:

   | Setting | Value |
   |---|---|
   | Framework Preset | Other |
   | Root Directory | `web` |
   | Build Command | leave empty |
   | Output Directory | leave empty |
   | Environment Variables | none |

4. Press **Deploy**.

## Check it

- [ ] The first image loads and the call is **Pass**.
- [ ] "Out of focus" at 4 px gives **Reject**, and the cells turn pink.
- [ ] "Tissue fold" at 25% raises the Ki-67 index and gives **Review**.
- [ ] "JPEG compression" works. It uses the browser's own encoder.
- [ ] The chart in section 4 changes with the defect, and hovering shows numbers.
- [ ] The page reads well on a phone and in dark mode.
- [ ] The browser console shows no errors.

`web/vercel.json` allows only the site's own files, so a font or script from another site would be blocked.
