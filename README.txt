MALITRA INTERNATIONAL - MULTI-PAGE SITE (GitHub Pages)
======================================================
site/   = the website (this folder's contents go in the repo root)
build/  = generator, optional. Only needed to add or change products.

1) FILL IN BEFORE GOING LIVE
   - site/js/config.js : WhatsApp number, email, Web3Forms key. Edit only this file.

2) QUOTE FORM KEY (free)
   - https://web3forms.com , enter malitrainternational@gmail.com , copy the Access Key from the
     email, paste it into site/js/config.js as web3formsKey.

3) PUBLISH ON GITHUB PAGES
   a. Create a PUBLIC repository (free Pages needs public), e.g. "malitra-site".
   b. Put the CONTENTS of the site/ folder at the repo root (index.html, images/, css/, CNAME ...).
      The GitHub web uploader accepts only ~100 files at a time and this site has 500+, so use git:
          cd site
          git init -b main
          git add -A && git commit -m "Malitra site"
          git remote add origin https://github.com/<you>/malitra-site.git
          git push -u origin main
      (GitHub Desktop works too.)
   c. Repo > Settings > Pages > Source: "Deploy from a branch" > main / (root) > Save.
   d. Settings > Pages > Custom domain: www.malitrainternational.com (the CNAME file already says this).
      Tick "Enforce HTTPS" once it becomes available.
   IMPORTANT: the pages use root paths (/css/site.css). They work on a custom domain, or on a repo named
   <you>.github.io. They will NOT look right at <you>.github.io/malitra-site/ - so set the custom domain.

4) GODADDY DNS (domain > DNS)
   - CNAME   www  ->  <your-github-username>.github.io
   - For the bare domain (malitrainternational.com) add four A records, host @ :
       185.199.108.153   185.199.109.153   185.199.110.153   185.199.111.153
   - Delete any old records pointing to Netlify. Keep MX records if you use GoDaddy email.
   - DNS can take from minutes to a few hours.

5) ADD OR CHANGE PRODUCTS
   - Photo into site/images/, entry into site/data/products.json
     (article, name, slug, section, category, cat_id, image, detail).
   - Run  python3 build/build.py  then commit and push site/.

6) GOOGLE SEARCH CONSOLE
   - search.google.com/search-console > Add property > URL prefix https://www.malitrainternational.com/ > verify.
   - Sitemaps > enter  sitemap.xml  > Submit. Then URL Inspection > Request indexing for the homepage.
