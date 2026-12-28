# Error AI Analysis (Odoo 16 Community)

Voegt de knop **Analyseren met AI** toe aan de foutvensters in de Odoo-backend. Claude legt uit wat er misgaat en welke stappen de gebruiker kan nemen. Vraagt de fout om hulp van een ander, dan toont het venster de contactgegevens van support.

| | Interne gebruiker | Beheerder (Instellingen-rechten) |
|---|---|---|
| Uitleg en stappen in gewone taal | ja | ja |
| Verwijzing naar support | als de gebruiker het niet zelf kan oplossen | idem |
| Technische oorzaak en voorstel voor een fix | nee | ja |

De knop verschijnt bij validatie- en gebruikersfouten, serverfouten en JavaScript-fouten. Toegangsfouten en de rode melding over ongeldige velden vallen er bewust buiten.

## Installatie

1. Installeer de Python-bibliotheek in de omgeving van Odoo: `pip install -r requirements.txt` (Python 3.9 of hoger).
2. Zet de map `error_ai_analysis` in het addons-pad, herstart Odoo en installeer de module.
3. Vul onder **Instellingen > Algemene instellingen > AI-foutanalyse** de Claude API-sleutel en de supportgegevens in.
4. Herlaad de browser. De knop is zichtbaar zodra er een sleutel is ingevuld.

## Wat er naar Anthropic gaat

Pas na een klik op de knop: de foutmelding, de traceback, de naam van het scherm en model, de betrokken modules met versie, en stukken Python-broncode rond de foutregels.

Veldwaarden van het record worden niet meegestuurd. Een foutmelding kan zelf wel een naam of bedrag bevatten. De `DETAIL`-regel van PostgreSQL, waar recordwaarden in staan, wordt verwijderd.

## Goed om te weten

- Een analyse houdt één Odoo-worker maximaal 80 seconden bezet. Zet `limit_time_real` en de timeout van de reverse proxy hoger dan dat.
- De API-sleutel staat in de systeemparameters en is leesbaar voor beheerders.
- Claude Opus 5.6 is de standaard en vereist 30 dagen dataretentie bij Anthropic. Sonnet en Haiku zijn goedkoper en in de instellingen te kiezen.

## Tests

`odoo-bin -d <testdatabase> -i error_ai_analysis --test-tags /error_ai_analysis --stop-after-init`

De tests roepen de Claude API niet aan.
