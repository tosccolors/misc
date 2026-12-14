====================
Partner Extra Emails
====================

* Adds a plain text field **Herinneringsemail** (``email_extra``) to contacts
  (``res.partner``), shown on its own line right below the email field.
  Multiple addresses can be entered, for example ``xyz@xyz.com; zyx@zyx.com``.
* The standard **Email** field accepts multiple addresses separated by ``;`` or
  ``,``. On save they are stored as ``a@x.com, b@y.com`` (comma-separated),
  because Odoo splits multiple addresses on commas when sending mail.

**Note:** do not use multiple addresses in the email field of contacts with
portal access; the login and the Keycloak integration expect a single address.
