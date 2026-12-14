====================
Partner Extra Emails
====================

Reminder Email
==============

Adds a **Reminder Email** field (``email_extra``) to contacts (``res.partner``)
that can hold multiple email addresses separated by ``;`` or ``,``.
For example: ``xyz@xyz.com; zyx@zyx.com``

* The field is shown on the contact form, right below the email field, and can
  be searched from the search bar.
* On save, the addresses are normalized to ``a@x.com; b@y.com`` and duplicates
  are removed.
* Invalid addresses raise an error.
* ``partner._get_email_extra_list()`` returns the valid addresses as a list.

Standard email field
====================

The standard **Email** field can also hold multiple addresses separated by
``;`` or ``,``.

* On save, the value is stored as ``a@x.com, b@y.com`` (comma-separated),
  because Odoo splits multiple addresses on commas when sending mail.
* Duplicate addresses are removed.
* When there are multiple addresses, each address is validated; a single
  address is not validated further (standard Odoo behaviour).

**Note:** do not use multiple addresses in the email field of contacts that have
(or will get) portal access. The login and the Keycloak integration expect a
single email address.

Translations
============

A Dutch translation is included (``i18n/nl.po``); the field is shown as
*Herinneringsemail* for Dutch users.
