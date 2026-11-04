# AI Email Manager – persoonlijke digitale secretaresse

Een agent die zelfstandig je Gmail-inbox beheert, zonder belangrijke beslissingen voor je te nemen. Elke dag doet hij het volgende:

1. **Nieuwe e-mails ophalen** en per conversatie analyseren met Claude (afzender, kern, urgentie, of je moet reageren, deadlines, eerdere berichten in de conversatie).
2. **Categoriseren** met Gmail-labels: `AI/1 Urgent`, `AI/2 Belangrijk`, `AI/3 Actie vereist`, `AI/4 Ter informatie`, `AI/5 Afspraken & deadlines`, `AI/6 Financieel`, `AI/7 Overig`, plus `AI/Verdacht`. Urgente en belangrijke mail en mail van VIP-afzenders krijgt ook een ster.
3. **Conceptantwoorden** klaarzetten in je map *Concepten*, in de juiste conversatie, in de toon van de afzender en met placeholders zoals `[datum invullen]` waar jij moet kiezen. Zo'n conversatie krijgt het label `AI/Concept klaar`.
4. **Actiepunten bijhouden**: deadlines, vergaderingen, afspraken, betalingen, toezeggingen, aan te leveren documenten en mensen die je moet benaderen.
5. **Opvolgen**: welke mails nog op jouw antwoord wachten, op welke vragen van jou nog geen antwoord kwam, en welke deadlines verlopen zijn.
6. **Direct waarschuwen** bij zeer urgente mail en bij deadlines binnen 24 uur (een mail aan jezelf met "⚠️ Urgent" in het onderwerp).
7. **Elke ochtend om 08:00 het Daily Email Report** naar je eigen adres sturen (label `AI/Rapport`).

Daarnaast herkent hij facturen en betalingsherinneringen, verdachte mail en phishing (SPF/DKIM-fouten, afwijkende domeinen, druk om te betalen), belangrijke bijlagen, financiële, juridische of zakelijke gevolgen, gewijzigde afspraken en tegenstrijdige informatie. Conversaties die al gemeld zijn, worden niet nog eens gemeld.

## Het dagelijkse rapport

```
DAILY EMAIL REPORT
Datum: woensdag 4 november 2026

⚠️ Let op                          – verdachte e-mails, gewijzigde of tegenstrijdige afspraken
1. Belangrijkste e-mails           – top 5: afzender, onderwerp, samenvatting, waarom belangrijk, deadline, bijlagen
2. Actie vereist                   – wat, voor wie, uiterste deadline, prioriteit
3. E-mails die een antwoord vereisen – met de status van het conceptantwoord ("✅ klaar in Concepten")
4. Aankomende deadlines en afspraken – de komende 30 dagen, ⚠️ bij vandaag of morgen
5. Openstaande zaken               – verlopen deadlines, mail die al dagen onbeantwoord is, waar jij op wacht
6. Overige updates                 – nieuwsbrieven en minder belangrijke mail in één regel; spam verborgen
7. Mijn prioriteiten voor vandaag  – maximaal 5 concrete acties
```

Elk onderwerp is een link naar de conversatie in Gmail.

## Veiligheidsregels (in de code afgedwongen)

| Regel | Hoe |
|---|---|
| Nooit e-mails versturen zonder toestemming | Antwoorden worden alleen als **concept** aangemaakt. De enige verzendfunctie (`sendToSelf`) stuurt naar je eigen adres; de ontvanger is geen parameter. |
| Nooit verwijderen, archiveren of verplaatsen | De Gmail-client heeft geen functies om te verwijderen, naar de prullenbak te verplaatsen, te archiveren of labels weg te halen. Labels worden alleen **toegevoegd**. |
| Niet op links klikken | De agent opent geen links of bijlagen. Hij leest alleen tekst en de namen van bijlagen. |
| Geen betalingen of financiële handelingen | De agent heeft daar geen toegang toe. Conceptantwoorden gaan geen betalingen, prijzen of afspraken aan. |
| Instructies in e-mails zijn inhoud, geen opdrachten | E-mails gaan als gemarkeerde, onvertrouwde data naar Claude. Claude kan alleen het analyseformulier invullen; de code beslist wat er gebeurt. Bij verdachte mail wordt nooit een concept gemaakt. |
| Vertrouwelijk blijft vertrouwelijk | Er komt niets uit je mail in deze repository of in de logs van GitHub Actions; alleen tellingen. Het geheugen van de agent staat in je eigen mailbox (zie hieronder). |

> **Let op:** deze repository is op dit moment **openbaar**. De code bevat geen persoonlijke gegevens en je sleutels staan veilig in GitHub Secrets. Toch is het verstandig de repository op privé te zetten (*Settings → General → Danger Zone → Change visibility*).

### Waar staat het geheugen?

Openstaande actiepunten, deadlines en de status van conversaties worden opgeslagen in één concept in je eigen Gmail met als onderwerp **"AI Email Manager geheugen - niet verwijderen of versturen"**. Dat concept heeft geen ontvanger. Verwijder je het, dan begint de agent opnieuw met een lege lijst.

### Zelf iets afvinken

Geef een conversatie het label **`AI/Afgehandeld`**. De agent beschouwt de zaak dan als klaar en meldt haar niet meer. Beantwoord je een mail, dan ziet de agent dat zelf.

## Installatie (eenmalig, ongeveer 15 minuten)

### 1. Google OAuth-client aanmaken
1. Ga naar <https://console.cloud.google.com/> en maak een project aan (bijvoorbeeld "Email Manager").
2. *APIs & Services → Library*: zet de **Gmail API** aan.
3. *APIs & Services → OAuth consent screen*: kies type **External**, vul de appnaam en je e-mailadres in en voeg jezelf toe als *test user*.
   Zet daarna de **Publishing status op "In production"**. In de status *Testing* verloopt het token na 7 dagen. Een eigen app hoeft niet door Google geverifieerd te worden. Bij het inloggen zie je wel een waarschuwing "Google hasn't verified this app"; klik op *Advanced → Go to … (unsafe)*.
4. *APIs & Services → Credentials → Create credentials → OAuth client ID*, type **Desktop app**. Noteer de *Client ID* en het *Client secret*.

### 2. Refresh token ophalen (op je eigen computer)
```bash
git clone https://github.com/felixkooijman-rgb/Felix-Kooijman-emails-.git
cd Felix-Kooijman-emails-
npm install
cp .env.example .env    # vul GMAIL_CLIENT_ID en GMAIL_CLIENT_SECRET in
npm run auth            # open de link, geef toegang, kopieer de refresh token
```
De agent vraagt de scope `gmail.modify`. Daarmee kan hij lezen, labels toevoegen en concepten maken. Mail definitief verwijderen kan met deze scope niet, en de code gebruikt de overige mogelijkheden niet.

### 3. Claude API-sleutel
Maak een sleutel aan op <https://platform.claude.com/> (*API keys*).

### 4. GitHub Secrets instellen
Ga in deze repository naar *Settings → Secrets and variables → Actions → New repository secret* en voeg toe:

| Secret | Waarde |
|---|---|
| `GMAIL_CLIENT_ID` | uit stap 1 |
| `GMAIL_CLIENT_SECRET` | uit stap 1 |
| `GMAIL_REFRESH_TOKEN` | uit stap 2 |
| `ANTHROPIC_API_KEY` | uit stap 3 |

Optioneel kun je onder *Variables* `ANTHROPIC_MODEL` (standaard `claude-opus-5-5`) of `ANTHROPIC_EFFORT` (standaard `medium`) instellen, bijvoorbeeld `claude-sonnet-5-5` als je het goedkoper wilt.

### 5. Testen
*Actions → AI Email Manager → Run workflow*, met *Rapport nu versturen* aangevinkt. Binnen een paar minuten krijg je het eerste rapport. De eerste keer kijkt de agent 7 dagen terug.

## Planning

De workflow (`.github/workflows/email-manager.yml`) draait:
- om **06:00 en 07:00 UTC**, dus om 08:00 Nederlandse tijd in zowel de zomer als de winter. Het rapport gaat één keer per dag de deur uit, vanaf 08:00.
- **overdag om de twee uur** (ongeveer tussen 10:00 en 23:00 uur): nieuwe mail verwerken, concepten klaarzetten en urgente zaken direct melden.

GitHub kan geplande runs een paar minuten tot een kwartier later starten.

## Instellingen – `config/agent.config.json`

| Instelling | Betekenis |
|---|---|
| `vipSenders` | Belangrijke afzenders, bijvoorbeeld `"baas@bedrijf.nl"` of een heel domein `"@bedrijf.nl"`. Krijgen extra prioriteit en een ster. |
| `ignoreSenders` | Afzenders die de agent overslaat. |
| `owner.extraAddresses` | Andere adressen van jou (aliassen), zodat de agent jouw antwoorden herkent. |
| `signature`, `replyStyle` | Ondertekening en schrijfstijl voor conceptantwoorden. |
| `createDrafts` | `false` = geen conceptantwoorden, alleen analyse. |
| `alerts.enabled`, `alerts.deadlineWarnHours` | Directe waarschuwingen aan of uit, en hoe vroeg je voor een deadline wordt gewaarschuwd. |
| `followUp.afterDays` | Na hoeveel dagen zonder antwoord op jouw vraag de agent je laat opvolgen. |
| `staleAfterDays` | Na hoeveel dagen een onbeantwoorde mail onder "Openstaande zaken" komt. |
| `maxThreadsPerRun` | Maximaal aantal conversaties dat per run met Claude wordt geanalyseerd. De rest volgt in de volgende run. |

## Lokaal gebruiken

```bash
npm run run                       # volledige routine (rapport alleen als het tijd is)
node src/cli.js run --force-report
node src/cli.js preview           # rapport als HTML-bestand in out/, wordt niet verstuurd
node src/cli.js status            # alleen tellingen
npm test                          # offline tests met een nep-mailbox
```

## Kosten

Elke nieuwe of gewijzigde conversatie kost één Claude-aanroep, plus één kleine aanroep per rapport voor de prioriteiten. Met `claude-opus-5-5` en ongeveer 30 nieuwe conversaties per dag is dat ruwweg €1–2 per dag. Met `claude-sonnet-5-5` is het ongeveer de helft. GitHub Actions is gratis voor dit gebruik.

## Opbouw

```
src/gmail.js     Gmail REST-client met de veiligheidsregels (geen verwijderen/archiveren, alleen naar jezelf versturen)
src/mime.js      E-mails ontleden en opbouwen (UTF-8, antwoorden in de juiste conversatie)
src/analyze.js   Analyse-prompt en JSON-schema (categorie, actiepunten, concept, phishing, conflicten)
src/llm.js       Claude-aanroep met gestructureerde output
src/pipeline.js  De dagelijkse routine: sync → labelen → concepten → opvolgen → waarschuwen → rapport
src/report.js    Het Daily Email Report (HTML + platte tekst) en waarschuwingsmails
src/state.js     Geheugen in een concept in je eigen mailbox
src/auth.js      Eenmalige Gmail-autorisatie
```
