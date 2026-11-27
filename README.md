# Computer Setup Inventory System

A desktop application for tracking computers, assignments, maintenance, usage, and inventory activity.

![CSIS interface direction](docs/ui-design-preview.png)

## UX direction

The interface is designed for fast, repeatable inventory work:

- A persistent left navigation keeps the main workflows discoverable.
- The overview brings device, maintenance, and user counts into one scan-friendly workspace.
- Tables use restrained color, stronger headers, row selection, and consistent spacing for dense data.
- Forms and dialogs use a shared control system with clear labels, keyboard focus, and one primary action.
- Manager actions are grouped around the inventory table: add, assign, update status, and record usage.

The image above is a design preview for the intended dashboard direction. The implemented application uses the same navigation, palette, hierarchy, and component treatment.

## Run locally

1. Create the MySQL database and required tables (`inventory`, `users`, `maintenance`, `assignments`, `activity_logs`, and `usage_logs`).
2. Configure the database variables shown in [`.env.example`](.env.example). Use a dedicated database user rather than the MySQL root account.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the application:

   ```bash
   python main.py
   ```

Existing plaintext passwords are upgraded to secure PBKDF2 hashes after the next successful login.
