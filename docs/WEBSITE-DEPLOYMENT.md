# Website deployment

V3.0 is a static, responsive professional website. Open docs/index.html locally with the assets folder alongside it. No build, third-party scripts, cookies, contact forms or analytics are required.

Preview uses case-study links on portfolio-v2. After merging the portfolio, replace /blob/portfolio-v2/ with /blob/main/ and the root branch link in docs/index.html, and remove the optional preview branch switch in site.js. Keep portfolio-v2 until links are switched.

To publish after review: repository Settings > Pages > Deploy from a branch > main > /docs > Save. Expected project URL: https://fab-fallas.github.io/Cybersecurity-Portfolio/ (not yet verified as deployed). Source files are ready; Pages settings must be configured by the repository owner.

Before publication, review public content, check all links, inspect desktop and mobile layouts, test keyboard navigation and filters, and verify actual HTTP response headers. The CSP meta tag is a document-level restriction, not a complete response-header policy. Do not claim a security audit or deployed site until verified.

Official documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
