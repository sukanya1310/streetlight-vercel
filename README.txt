STREETLIGHT HUB — VERCEL + NEON

This version stores accounts and reports in PostgreSQL.
Use the free Vercel Hobby plan for personal projects and Neon Free for the database.
Keep all secrets out of GitHub.

1. Create a Neon project at https://neon.com/ and copy its pooled PostgreSQL
   connection string (including sslmode=require).
2. Create a new private GitHub repository and upload the extracted project files.
   The files app.py, app.js, index.html, requirements.txt and vercel.json
   must be at the repository root.
3. In Vercel, import that repository as a Flask project.
4. Before deploying, add these environment variables for Production:
       DATABASE_URL = the private Neon connection string
       STREETLIGHT_ADMIN_PASSWORD = a unique private password, 10–128 characters
5. Deploy. Log in as admin using the password from step 4.

The first successful request initializes the database. The password environment
variable does not reset an existing admin password. Use the Password button to
change it after signing in. Use the same database only for one environment.

The map is illustrative. Test accounts, reports and permissions before sharing
the site. This package has not been deployed or tested against your Neon database.
