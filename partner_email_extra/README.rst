====================
Partner Extra Emails
====================

Herinneringsemail
=================

Voegt een veld **Herinneringsemail** (``email_extra``) toe aan contacten
(``res.partner``), waarin meerdere e-mailadressen gescheiden door ``;`` of ``,``
kunnen worden ingevuld. Bijvoorbeeld: ``xyz@xyz.com; zyx@zyx.com``

* Veld op het contactformulier, direct onder het e-mailveld, en doorzoekbaar in de zoekbalk.
* Bij opslaan worden de adressen genormaliseerd naar ``a@x.nl; b@y.nl`` en worden
  dubbele adressen verwijderd.
* Ongeldige adressen geven een foutmelding.
* ``partner._get_email_extra_list()`` geeft een lijst met de geldige adressen.

Standaard e-mailveld
====================

In het standaard veld **E-mail** mogen ook meerdere adressen staan, gescheiden
door ``;`` of ``,``.

* Bij opslaan wordt dit omgezet naar ``a@x.nl, b@y.nl`` (komma), omdat Odoo bij
  het versturen van mail meerdere adressen op komma's splitst.
* Dubbele adressen worden verwijderd.
* Bij meerdere adressen wordt elk adres gecontroleerd; een enkel adres wordt niet
  extra gecontroleerd (standaard Odoo-gedrag).

**Let op:** gebruik geen meerdere adressen in het e-mailveld van contacten met
(of die krijgen) portaltoegang. De login en de koppeling met Keycloak gaan uit
van één e-mailadres.
