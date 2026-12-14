=======================
Partner Required Fields
=======================

Configure which contact (``res.partner``) fields are required, separately for
**individuals** and **companies**. The configuration can be changed at any time
from the user interface, without code changes or module updates.

Features
========

* Two configuration screens: **Required Fields: Individuals** and
  **Required Fields: Companies**.
* Required fields are shown in red on the contact form and block saving. They
  switch along immediately when the contact type is changed.
* Per rule:

  * **Also for Child Contacts**: also apply the rule to contacts and addresses
    under a parent company (invoice/delivery addresses, employees). Off by
    default: only main contacts are checked.
  * **Enforce Everywhere**: also check on every save (imports, API, website,
    portal, other modules), not only in the form. Off by default.
  * **Error Message**: optional custom message for the server-side check.
  * **On Form**: read-only indicator; rules for fields that are not on the
    contact form are highlighted in orange, because users cannot fill them in.

* Rules can be archived, sorted and filtered.

Wireframes
==========

Configuration screen
--------------------

.. image:: static/description/wireframe_config.svg
   :alt: Required Fields: Individuals configuration screen

*Required Fields: Companies* has the same layout, with the rules for companies.

Effect on the contact form
--------------------------

.. image:: static/description/wireframe_form.svg
   :alt: Effect on the contact form for an individual

Configuration
=============

#. Install the module (depends on ``contacts``).
#. Add users who may change the configuration to the group
   **Partner Required Fields Manager** (the administrator is added by default).
#. Go to *Contacts > Configuration > Required Fields* and add rules for
   individuals and companies.

Security
========

* **Partner Required Fields Manager**: create, edit and delete rules; sees the
  menu.
* **Internal User**: read rules (needed for the form logic).
* **Bypass Partner Required Fields**: exempt from the server-side check, for
  example for imports and data migrations.

The server-side check can also be skipped from code with the context key
``skip_partner_required_check=True``.

Technical notes
===============

* Fields are made required by adding an ``attrs="{'required': [...]}"`` domain
  to the top-level fields of every ``res.partner`` form view (``_get_view``),
  based on ``is_company`` and ``parent_id``. Fields inside inline sub-views
  (such as the ``child_ids`` form) are left untouched.
* Existing ``required`` and ``invisible`` conditions are respected: an already
  required field stays required, and a field is only required while visible.
* View caches are cleared whenever a rule is created, changed or deleted.
* Only stored, editable fields can be selected; boolean, binary and similar
  field types are excluded. Numeric fields always count as filled (0 is a
  value).
* Existing contacts that miss required fields must be completed when they are
  next saved from the form.

Translations
============

Dutch translation included in ``i18n/nl.po``.
