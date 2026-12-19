# RobustemixLab.org

The Robustemix Lab website: a static site served by Cloudflare Pages.

## Editing

All text lives in `content.py`. After a change:

```bash
python build.py          # regenerate public/
python build.py --check  # confirm the committed pages are current
```

Commit both the edit and the regenerated `public/` folder. No dependencies are needed.

## Deploying on Cloudflare

`wrangler.jsonc` tells Cloudflare to serve the `public/` folder, so the dashboard needs no output directory.

1. Cloudflare dashboard → **Compute** → **Workers & Pages** → **Create** → connect this GitHub repository.
2. Project name **`robustemixlab-org`** (it must match the name in `wrangler.jsonc`). Leave the build command
   empty and the deploy command as `npx wrangler deploy`. Pick the branch that holds the site.
3. **Deploy**. The site appears at a `workers.dev` address.
4. In the project → **Settings** → **Domains & Routes** → add the custom domains `robustemixlab.org` and
   `www.robustemixlab.org`.

Every push to that branch republishes the site.

## Contact address

The site shows `contact@robustemixlab.org`. To make it deliver: Cloudflare dashboard →
the `robustemixlab.org` domain → **Email** → **Email Routing** → enable, then add a rule
that forwards `contact` to an inbox you read.

## Licence

MIT, see `LICENSE`.
