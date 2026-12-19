# RobustemixLab.org

The Robustemix Lab website: a static site served by Cloudflare Pages.

## Editing

All text lives in `content.py`. After a change:

```bash
python build.py          # regenerate public/
python build.py --check  # confirm the committed pages are current
```

Commit both the edit and the regenerated `public/` folder. No dependencies are needed.

## Deploying on Cloudflare Pages

1. Cloudflare dashboard → **Compute** → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**.
2. Authorise GitHub and pick this repository.
3. Build settings: framework preset **None**, build command **empty**, build output directory **`public`**.
   Choose the production branch that holds the site.
4. **Save and Deploy**. The site appears at a `*.pages.dev` address.
5. In the Pages project → **Custom domains** → add `robustemixlab.org` and `www.robustemixlab.org`.
   Cloudflare creates the DNS records itself because the domain is registered there.

Every push to the production branch republishes the site.

## Contact address

The site shows `contact@robustemixlab.org`. To make it deliver: Cloudflare dashboard →
the `robustemixlab.org` domain → **Email** → **Email Routing** → enable, then add a rule
that forwards `contact` to an inbox you read.

## Licence

MIT, see `LICENSE`.
