# Terms of the comments — English, French, German, Dutch

## What

Glossary behind the translation files of the configuration fork (`src/fr.yaml`, branch
`weishaupt-L`): one row per term used in the comments of the lots, not per comment string. A
comment is translated by putting the terms of its row(s) together; it counts as `vendor` when
every term has a vendor source, as `provisional` when one of its terms is provisional, as
`owner` otherwise. Names, value lists and units are not translated and have no row.

Status `vendor`: the French term is printed in a French edition of a vendor manual, cited by
document and page. Status `owner`: no manual at hand gives a term; the proposal, in ordinary
heating or computing vocabulary, was read and accepted by the owner of the project, who
operates the test installation (2026-11-18, section "To validate"). Status `provisional`: no
manual gives a term and the proposal has not been read; to be replaced or accepted. A term
found later in a manual or on the display of a device replaces an `owner` or `provisional`
one.

The German column (2026-12-14) has its own source and status columns, at the end of the
table: a French status says nothing about the German term. German status `vendor`: the term is
printed in a German edition of a vendor manual (refs ending in `-de`, below). German status
`provisional`: no German manual at hand gives the term; the proposal is ordinary German heating
vocabulary and has not been read by a German-speaking reader. No German term is `owner`. German
terms used by `src/de.yaml` that have no row in the glossary are listed in "German terms without
a row above".

Dutch (2026-12-14) has a section of its own, "Dutch terms", with its own source and status: no
French or German status says anything about a Dutch term, and the release script counts the
Dutch provisional terms there.

## How it was established

Read on 2026-11-17 in the operator's copies of the vendor manuals, French editions, with the
English editions of the same documents where the operator has them to pair a French term with
the English one. No page or passage is copied here: only the term, the document and the page.
The page is the number printed in the footer.

| Ref | Device | Title | Document | Edition | Language |
|---|---|---|---|---|---|
| KA | system manager WCM-KA | Notice de montage et de mise en service, Manager de cascade WCM-KA 3.0 | 83258404 | 1/2013-04, 123 pages | French |
| FS | room unit WCM-FS, heating module WCM-EM | Notice de montage et de mise en service, Commande à distance WCM-FS 2.0 et module d'extension WCM-EM 2.1 | 83277504 | 3/2012-10, 111 pages | French |
| FS-en | the same | Installation and operating instruction, Remote control station WCM-FS 2.0 and extension module WCM-EM 2.1 | 83277502 | 3/2012-10, 106 pages | English |
| FSU-en | room unit WCM-FS, user manual | Operating instruction, Remote control station WCM-FS 2.0 | 83277702 | 1/2012-04, 43 pages | English |
| FB | older room unit WCM-FB, user manual | Notice d'utilisation, Commande à distance WCM-FB | 83053304 | 1/2005, 28 pages | French |
| WTC | boiler WTC-GB | Notice de montage et de mise en service, Chaudière à condensation gaz WTC-GB 120 … 300-A | 83251704 | 1/2020-08, 128 pages | French |
| WTC-en | the same | Installation and operating instruction, Gas condensing boiler WTC-GB 120 … 300-A | 83251702 | 1/2011-02, 106 pages | English |
| SEP | hydraulic separation of a boiler cascade | Notice de montage et de mise en service, Système de séparation hydraulique pour cascade de WTC-GB 120 … 300-A | 83310404 | 1/2020-10, 36 pages | French |
| KA-de | system manager WCM-KA | Montage- und Betriebsanleitung, Kaskadenmanager WCM-KA 3.0 | 83258401 | 1/2013-04, 119 pages | German |
| FS-de | room unit WCM-FS, heating module WCM-EM | Montage- und Betriebsanleitung, Fernbedienstation WCM-FS 2.0 und Erweiterungsmodul WCM-EM 2.1 | 83277501 | 3/2012-10, 107 pages | German |
| FSU-de | room unit WCM-FS, user manual | Bedienungsanleitung, Fernbedienstation WCM-FS 2.0 | 83277701 | 1/2012-04, 43 pages | German |
| WTC-de | boiler WTC-GB | Montage- und Betriebsanleitung, Gas-Brennwertkessel WTC-GB 210 … 300-A | 83251701 | 1/2025-01, 116 pages | German |
| KA-nl | system manager WCM-KA | Montage- en bedieningsrichtlijnen, Cascademanager WCM-KA 3.0 | 83258407 | 1/2013-04, 118 pages | Dutch |
| FS-nl | room unit WCM-FS, heating module WCM-EM | Montage- en bedieningsrichtlijnen, Afstandsbedieningseenheid WCM-FS 2.0 en uitbreidingsmodule WCM-EM 2.1 | 83277507 | 3/2012-10, 107 pages | Dutch |
| FSU-nl | room unit WCM-FS, user manual | Bedieningsrichtlijnen, Afstandsbedieningseenheid WCM-FS 2.0 | 83277707 | 1/2012-04, 46 pages | Dutch |
| WTC-nl | boiler WTC-GB | Montage- en bedieningsrichtlijnen, Gascondensatieketel WTC-GB 120 … 300-A | 83251707 | 1/2020-08, 124 pages | Dutch |
| OB-nl | oil boiler WTC-OB | Montage- en bedieningsrichtlijnen, Stookoliecondensatieketel WTC-OB 20 … 35-B | 83314007 | 1/2020-08, 148 pages | Dutch |
| OB-de | oil boiler WTC-OB | Montage- und Betriebsanleitung, Öl-Brennwertkessel WTC-OB 20 … 35-B | 83314001 | 1/2024-06, 148 pages | German |

The four German editions (refs ending in `-de`) were read on 2026-12-14 in the public copies
on the vendor's web site, for the German column only. KA-de and FS-de are the same editions as
KA and FS, with other page numbers. WTC-de is a later edition than WTC and covers the WTC-GB
210 … 300-A only, not the 120 … 170 sizes; the parameter and information-value numbers it
prints are the ones the lots use. The German manual of the WTC-OB (83314001) was not read.

The five Dutch editions (refs ending in `-nl`) were read on 2026-12-14 in the public copies on
the vendor's web site, for the section "Dutch terms" only; KA-nl, FS-nl and FSU-nl are the same
editions as KA, FS and FSU-en, WTC-nl the same as WTC. Page numbers are the printed footer
numbers.

By its number, KA is the French edition of the German manual 83258401 that
`settings-writes.md` cites; there is no English edition of it at hand. The French user manual of the WCM-FS 2.0 (French edition
of 83277702) is not at hand either. Also in the operator's folder and not used: a spare-parts
list of the WTC-GB (2020, three languages; three device names checked in it), the planning
manual of the WTC-GB (document 83527405, title page read only) and a product brochure.

The system-manager settings of lot C were matched to the numbered parameters of KA by range,
unit and factory value: `BlockingTime` = 537 (0 to 30 min, certain), `DHWSwitchDiff` = 575
(-10 to -1 K, certain), `DHWLoadTime` = 577 (10 to 180 min, certain), `LegionellaSetpoint` =
580 (40 to 80 °C; 574 has the same range), `RegulationP` = 539 (10 to 300) and `RegulationI` =
540 (10 to 200), both certain and added on 2026-11-18, `LegionellaCirculationTime` = 583 (3 to 20 min,
certain), `ChangeOverTime` = 532 (factory 50 h as read on the installation; the manual prints
1 to 400 h, the lot 0 to 250), `DeCoupleMinTemp` = 552 by meaning only (the manual prints 8 to
78 °C, the lot 0 to 50; 8 to 78 from 3.2.1, `decouple-min-range`), `CalorifierSwitchDiff` not matched (no parameter prints 1 to 20 K).

## Glossary

| English (as the lots write it) | French | German | Source | Status | German source | German status |
|---|---|---|---|---|---|---|
| system manager (WCM-KA) | manager de cascade | Kaskadenmanager | KA p. 1, 8; WTC p. 60 | vendor | KA-de p. 1, 18 | vendor |
| room unit (WCM-FS) | commande à distance | Fernbedienstation | FS p. 1, 8; WTC p. 42 | vendor | FS-de p. 1; FSU-de p. 1 | vendor |
| heating module (WCM-EM) | module d'extension | Erweiterungsmodul | FS p. 1, 8; WTC p. 91 | vendor | FS-de p. 1, 96 | vendor |
| boiler; WTC | chaudière; chaudière WTC | Kessel; Brennwertkessel; Brennwertgerät (in the cascade) | KA p. 8, 18; FS p. 7 | vendor | WTC-de p. 1, 20 (Kesseltemperatur); KA-de p. 8, 18 | vendor |
| first boiler, second boiler | première chaudière, seconde chaudière | erstes, zweites Brennwertgerät | KA p. 18, 93 | vendor | KA-de p. 18 (Brennwertgerät); WTC-de p. 46 ("1. Gerät bei Kaskade") | vendor |
| cascade | cascade | Kaskade | KA p. 12, 18 | vendor | KA-de p. 18; WTC-de p. 46 | vendor |
| boiler sequence (of the cascade) | ordre d'enclenchement des chaudières | Kesselfolge; Folgewechsel | KA p. 82 | vendor | KA-de p. 76, 78 (531, 533, 534) | vendor |
| power controller (of the cascade); factor 1/P; factor I | régulateur de puissance; facteur 1/P; facteur I | Leistungsregler; 1/P-Faktor; I-Faktor | KA p. 89, 90 (539, 540) | vendor | KA-de p. 18, 84, 85 (539, 540) | vendor |
| running time | temps de marche; temps de fonctionnement | Laufzeit; Folgewechselzeit | KA p. 81; FS p. 94 | vendor | KA-de p. 77 (532); WTC-de p. 82 (W48) | vendor |
| heat source | générateur de chaleur | Wärmeerzeuger | FS p. 46 | vendor | FS-de p. 44 | vendor |
| heating circuit | circuit de chauffage | Heizkreis | FS p. 7, 9; KA p. 10 | vendor | KA-de p. 36; FS-de p. 46 | vendor |
| heat demand | demande de chaleur | Wärmeanforderung | KA p. 57, 91; WTC p. 16 | vendor | KA-de p. 54, 81; WTC-de p. 44 (i 13) | vendor |
| temperature | température | Temperatur | all manuals | vendor | all manuals; upstream key kept | vendor |
| temperature difference | différentiel de température | Differenztemperatur | KA p. 87; WTC p. 14 (also "écart de température", KA p. 97) | vendor | WTC-de p. 14, 48 (P 48) | vendor |
| setpoint | consigne; consigne de température | Sollwert; Solltemperatur | WTC p. 44, 46; KA p. 30 | vendor | WTC-de p. 44 (i 13); KA-de p. 89 | vendor |
| flow temperature | température de départ | Vorlauftemperatur | WTC p. 42; FS p. 28; KA p. 43 | vendor | WTC-de p. 44 (i 35); KA-de p. 54 | vendor |
| actual (flow temperature) | instantanée | aktuell | FS p. 28; WTC p. 55 | vendor | FS-de p. 35 (P331), 96 (P523) | vendor |
| flow setpoint | consigne de température départ | Vorlaufsollwert; Vorlaufsolltemperatur | WTC p. 14, 46 (i 13); FS p. 65, 78 | vendor | WTC-de p. 44 (i 13); KA-de p. 39 | vendor |
| requested (flow setpoint, flow temperature) | demandée | angefordert | no vendor term; nearest labels "Temp Cons syst" (FS p. 36), "Demande de chaleur maximale" (WTC p. 46) | owner | no German term; nearest "Wärmeanforderung" (KA-de p. 54) | provisional |
| maximum, minimum flow temperature | température de départ maximale, minimale | maximale, minimale Vorlauftemperatur | FS p. 57, 58; WTC p. 49; KA p. 57 | vendor | KA-de p. 54; WTC-de p. 47 (P 30, P 31) | vendor |
| limit (maximum flow temperature limit) | limite | Begrenzung | no vendor term; the manuals have no separate term | owner | no German term | provisional |
| return temperature | température retour | Rücklauftemperatur | WTC p. 47 (i 37) | vendor | WTC-de p. 45 (i 37) | vendor |
| flue gas temperature | température des fumées | Abgastemperatur | WTC p. 21, 90 (i 31) | vendor | WTC-de p. 44 (i 31) | vendor |
| boiler temperature | température chaudière | Kesseltemperatur | WTC p. 20; FS p. 59 | vendor | WTC-de p. 20, 85 | vendor |
| outside temperature | température extérieure | Außentemperatur | WTC p. 46 (i 33); FS p. 14; KA p. 34 | vendor | WTC-de p. 44 (i 33); upstream key kept | vendor |
| outside temperature, weighted over time | température extérieure pondérée | gedämpfte Außentemperatur | WTC p. 46 (i 12); FS p. 36; KA p. 62 | vendor | KA-de p. 59; FS-de p. 35 (P331); WTC-de p. 44 has "gemittelte" (i 12) | vendor |
| outside sensor B1 | sonde extérieure B1 | Außenfühler B1 | KA p. 10; FS p. 9; WTC p. 39 | vendor | WTC-de p. 47 (P 20), 82 (W33) | vendor |
| room temperature | température ambiante | Raumtemperatur | FS p. 28; KA p. 43 | vendor | KA-de p. 38; FS-de p. 40 (P522) | vendor |
| normal (room temperature setpoint) | normale | Normal Raumtemperatur | KA p. 39 (112); FS p. 32 (P112) | vendor | KA-de p. 38 (112); FS-de p. 31 (P112) | vendor |
| setback (room temperature setpoint) | réduite | Absenk Raumtemperatur | KA p. 40 (113); FS p. 32 (P113) | vendor | KA-de p. 38 (113); FS-de p. 31 (P113) | vendor |
| frost protection | protection hors-gel; hors-gel | Frostschutz; Raumfrosttemperatur | KA p. 45, 58; WTC p. 59 | vendor | KA-de p. 32, 42 (117) | vendor |
| outside temperature below which the frost protection starts | température limite hors-gel | Frostgrenze | FS p. 79 (P502); KA p. 59 (382) | vendor | KA-de p. 56 (382); FS-de p. 76 (P502) | vendor |
| summer / winter changeover | commutation été/hiver | Sommer/Winter Umschaltung | KA p. 46 (118); FS p. 32 (P119) | vendor | KA-de p. 43 (118); FSU-de p. 33 | vendor |
| steepness of the heating curve | pente de la courbe de chauffe | Steilheit der Heizkennlinie | FB p. 24; KA p. 43, 44 (116); FS p. 83, 84 | vendor | KA-de p. 40 (116); FSU-de p. 31 | vendor |
| optimised switch-on | optimisation au démarrage | Einschaltoptimierung | FS p. 80 (P503); KA p. 60 (383) | vendor | KA-de p. 57 (383); FS-de p. 77 (P503) | vendor |
| lead time (of the optimised switch-on) | durée d'anticipation | Vorverlegung | FS p. 80; KA p. 60 | vendor | KA-de p. 57 | vendor |
| boiler boost offset | surélévation de température chaudière avec circuit mélangé | Kessel-Mischerkreisüberhöhung | FS p. 60 (P424) | vendor | FS-de p. 57 (P424) | vendor |
| operating mode | mode de fonctionnement | Betriebsart | FS p. 28; KA p. 29; WTC p. 43 | vendor | KA-de p. 37 (111); WTC-de p. 44 (i 20) | vendor |
| operating phase | phase de fonctionnement | Betriebsphase | WTC p. 46, 89 (i 10) | vendor | WTC-de p. 44 (i 10) | vendor |
| status (of a boiler) | état | Status | WTC p. 42, 88 | vendor | KA-de p. 59 | vendor |
| status byte | octet d'état | Statusbyte | no vendor term | owner | no German term | provisional |
| broadcast by | diffusé par | gesendet von | no vendor term | owner | no German term | provisional |
| exchange (room unit / heating module) | échange | Datenaustausch | no vendor term | owner | no German term | provisional |
| burner | brûleur | Brenner | WTC p. 14 | vendor | WTC-de p. 13, 44 | vendor |
| burner load | puissance du brûleur | Brennerleistung; Leistung | WTC p. 14, 46 (i 11), 58 | vendor | WTC-de p. 14, 44 (i 11) | vendor |
| current (burner load) | actuelle | aktuell | KA p. 109; WTC p. 55 | vendor | FS-de p. 35 (P331) | vendor |
| minimum, maximum burner load | puissance minimale, maximale | minimale, maximale Leistung | WTC p. 50 (P 36, P 37) | vendor | WTC-de p. 47 (P 36, P 37) | vendor |
| current burner modulation | degré de modulation instantané | aktueller Modulationsgrad | KA p. 109 (603) | vendor | KA-de p. 18 (Modulationsgrad), 64 (603) | vendor |
| ionisation signal | signal d'ionisation | Ionisationssignal | WTC p. 46, 89 (i 32) | vendor | WTC-de p. 44 (i 32) | vendor |
| pump (of the boiler) | circulateur | Pumpe; drehzahlgeregelte Pumpe | WTC p. 46, 58 | vendor | WTC-de p. 44 (i 22), 48 (P 43 to P 46) | vendor |
| set speed of the PWM pump | consigne de vitesse du circulateur PWM | Solldrehzahl der PWM-Pumpe | WTC p. 89 (i 22), p. 62 (A32); "pompe PWM" FS p. 63 | vendor | WTC-de p. 81 (i 22 "Solldrehzahl Pumpe"); FS-de p. 45 (PWM-Pumpe) | vendor |
| burner operating hours | heures de fonctionnement du brûleur | Betriebsstunden Brenner | WTC p. 47 (i 43) | vendor | WTC-de p. 45 (i 43) | vendor |
| burner starts | démarrages brûleur | Brennerstarts | WTC p. 47 (i 42) | vendor | WTC-de p. 45 (i 42) | vendor |
| operating hours (counter other than the burner hours) | heures de fonctionnement | Betriebsstunden | no vendor term; the manuals have the burner counter only | owner | WTC-de p. 45 (i 43, of the burner only) | vendor |
| hours with mains on | heures sous tension | Stunden unter Netzspannung | no vendor term | owner | no German term | provisional |
| since the last service; maintenance counter | depuis le dernier entretien; compteur d'entretien | seit der letzten Wartung; Wartungszähler | WTC p. 47 (i 46), p. 77 | vendor | WTC-de p. 45 (i 46); "Wartungszähler" is not printed | provisional |
| info value (the WTC Info-menu values, i codes) | valeur d'information | Anlagenwert | the menu is "Info" and its values "valeurs de l'installation (i)" (WTC p. 46); the per-value wording "valeur d'information iNN" is not in a manual, accepted by the owner on 2026-11-18 | owner | WTC-de p. 44 ("Anlagenwerte (i)") | vendor |
| blocking time (before a further boiler of the cascade is switched on) | temps de blocage | Sperrzeit | KA p. 18, 86 (537) | vendor | KA-de p. 18, 81 (537) | vendor |
| de-couple sensor B22; hydraulic separator | sonde de bouteille casse-pression (B22); bouteille casse-pression | Weichenfühler B22; Weiche | KA p. 10 to 13, 70, 91; FS p. 9, 66 | vendor | KA-de p. 10, 63; WTC-de p. 45 (i 39) | vendor |
| plate exchanger, secondary side (sensor B22) | échangeur à plaques, côté secondaire | Plattenwärmetauscher sekundär | KA p. 14 to 16; SEP p. 10, 31 | vendor | KA-de p. 14 | vendor |
| domestic hot water; hot water | ECS (eau chaude sanitaire) | Warmwasser (WW) | FS p. 28, 89; KA p. 30; WTC p. 43 | vendor | KA-de p. 63, 89; WTC-de p. 44 | vendor |
| domestic hot water sensor B3 | sonde ECS B3 | Warmwasserfühler B3 | KA p. 10; FS p. 9; WTC p. 39 | vendor | KA-de p. 10; FS-de p. 9 | vendor |
| hot water setpoint; configured | consigne de température ECS; réglée | Warmwasser-Solltemperatur; eingestellt | KA p. 28, 30; WTC p. 44 | vendor | KA-de p. 89 (572) | vendor |
| priority of the hot water loading (over the heating circuit); parameter "DHW operation" | priorité de la charge ECS; paramètre "Service ECS" | Priorität Warmwasser-Ladung; Parameter WW-Betrieb | FS p. 59 (P423, P463), FS-en p. 55; KA p. 99 | vendor | FS-de p. 36 (P423), 56 | vendor |
| (hot water loading) with priority, in parallel, sliding | prioritaire, en parallèle, mobile | Vorrang, parallel, gleitend | FS p. 59, FS-en p. 55 | vendor | FS-de p. 56 | vendor |
| hot water exceed temperature | surélévation de température ECS | Warmwasser-Überhöhung | KA p. 98 (576); FS p. 87 (P603) | vendor | KA-de p. 91 (576); FS-de p. 84 (P603) | vendor |
| switching differential | différentiel de commutation | Schaltdifferenz | KA p. 97 (575); FS p. 86 (P602); WTC p. 51 (P 51) | vendor | KA-de p. 87, 91 (575); WTC-de p. 48 (P 51) | vendor |
| calorifier | stock tampon | Puffer | no sure vendor term: paired through WTC-en p. 25 and WTC p. 30 only; KA p. 93 (562) is the nearest parameter | owner | KA-de p. 87 (561, 562 "Pufferüberhöhung", "Pufferschaltdifferenz"); which parameter the register is stays a lead | vendor |
| maximum hot water loading time | temps de charge maximal pour l'ECS | maximale Warmwasser-Ladezeit | KA p. 99 (577); FS p. 88 (P604) | vendor | KA-de p. 92 (577); FS-de p. 85 (P604) | vendor |
| legionella protection; its setpoint | fonction anti-légionelle; consigne de température anti-légionelle | Legionellenschutzfunktion; Antilegionellen Solltemperatur | KA p. 101, 102 (579, 580); FS p. 89, 91 | vendor | KA-de p. 94, 95 (579, 580) | vendor |
| circulation pump; circulation | pompe de circulation ECS; circulation ECS | Zirkulationspumpe; Zirkulation | FS p. 10, 93, 94; KA p. 104 (583) | vendor | KA-de p. 10, 96, 97 (582, 583) | vendor |
| heating program 1 to 3 | programme de chauffe 1 … 3 | Heizprogramm 1 … 3 | FS p. 27, 78; KA p. 31, 49; FB p. 11 | vendor | KA-de p. 36; FSU-de p. 39 | vendor |
| hot-water program | programme ECS | Warmwasserprogramm | FS p. 32, 97; KA p. 106 | vendor | KA-de p. 30, 33 | vendor |
| circulation program | programme de circulation ECS | Zirkulationsprogramm | FS p. 95; KA p. 106 | vendor | KA-de p. 99 | vendor |
| holiday period; temperature level (of a holiday period) | vacances; niveau de température | Urlaubszeitraum; Temperaturniveau | FS p. 32 (P141, P142) | vendor | KA-de p. 43, 44 (141, 142); FSU-de p. 35, 36 | vendor |
| date; time | date; heure | Datum; Uhrzeit | FS p. 32 (P151, P152) | vendor | KA-de p. 98 (591, 592); upstream keys kept | vendor |
| slot (of a weekly program) | plage horaire | Heizphase (heating programs); Zeitfenster (hot-water and circulation programs, bare slots) | KA p. 48, 106; FB p. 7, 11 | vendor | FSU-de p. 39 ("Heizphase 1", heating program only); "Zeitfenster" is not printed, it is the word of upstream de.yaml | provisional |
| stored in the room unit | enregistré dans la commande à distance | in der Fernbedienstation gespeichert | no vendor term ("stored"); device name FS p. 1 | owner | no German term ("gespeichert"); device name FS-de p. 1 | provisional |
| Monday … Sunday | lundi … dimanche | Montag … Sonntag | KA p. 48, 66, 101; FS p. 39, 89; abbreviations FB p. 13 | vendor | KA-de p. 45, 63 (579); FSU-de p. 39 | vendor |
| day of the week; day of the month; month; year | jour de la semaine; jour du mois; mois; année | Wochentag; Tag des Monats; Monat; Jahr | KA p. 48; FB p. 15 | vendor | KA-de p. 29 (Wochentag); the others not printed | provisional |
| hour, minute, second; hours, minutes, seconds | heure, minute, seconde; heures, minutes, secondes | Stunde, Minute, Sekunde; Stunden, Minuten, Sekunden | FB p. 15; KA p. 27, 105, 110 | vendor | upstream de.yaml keys (hour, hours, minutes, seconds) kept; minute, second not printed | provisional |
| percent | pour cent | Prozent | no vendor term; the manuals print the sign only | owner | no German term; the manuals print the sign only | provisional |
| fault | défaut | Fehler | WTC p. 86; KA p. 31; FS p. 53 | vendor | WTC-de p. 84 (Fehlercode); KA-de p. 102 | vendor |
| warning | alarme | Warnung | WTC p. 86, 87, 90; FB p. 23 | vendor | WTC-de p. 82 (Warncode) | vendor |
| fault counters (of the boiler automat) | compteurs de défauts | Fehlerzähler | no vendor term; the manuals list the codes, not the counters | owner | no German term | provisional |
| first answer byte (of a memory read); number of bytes asked for | premier octet de la réponse; nombre d'octets demandés | erstes Antwortbyte; Anzahl der angefragten Bytes | no vendor term; not a manual notion | owner | no German term; not a manual notion | provisional |
| safety temperature limiter (eSTL) | thermostat de sécurité (limiteur) | Sicherheitstemperaturbegrenzer eSTB | WTC p. 89 (i 30), 90, 92 | vendor | WTC-de p. 13, 84 (F30) | vendor |
| flow sensor; return sensor; flue gas sensor; defective | sonde de départ; sonde de retour; sonde de fumées; défectueuse | Vorlauffühler; Rücklauffühler; Abgasfühler; defekt | WTC p. 90, 92 | vendor | WTC-de p. 84 (F31, F35, F37); "defekt" is not printed, the table names the sensor only | provisional |
| no flame at burner start; flame lost during operation; flame signal without a flame | pas de formation de flamme au démarrage du brûleur; perte de flamme en fonctionnement; flamme parasite | keine Flammenbildung beim Brennerstart; Flammenausfall im Betrieb; Flammenvortäuschung | WTC p. 90, 92 | vendor | WTC-de p. 82, 84 (W21, W22, F23) | vendor |
| air pressure switch; flue gas pressure switch; rest position | pressostat d'air; pressostat fumées; position de repos | Luftdruckwächter; Abgasdruckwächter; Ruhestellung | WTC p. 76, 92, 93 | vendor | WTC-de p. 84 (F32, F38, F45) | vendor |
| fan; fan speed not reached; fan standstill check | ventilateur; vitesse du ventilateur non atteinte; contrôle à l'arrêt du ventilateur | Gebläse; Gebläsedrehzahl wird nicht erreicht; Stillstandskontrolle Gebläse | WTC p. 92, 93 | vendor | WTC-de p. 84 (F38, F43, F44) | vendor |
| gas valve leaking; gas pressure too low | multibloc gaz non étanche; pression gaz trop faible | Gasventil undicht; Gasdruck zu gering | WTC p. 90, 92 | vendor | WTC-de p. 82, 84 (W47, F41) | vendor |
| water pressure too low | pression installation trop faible | Anlagendruck zu niedrig | WTC p. 92 | vendor | WTC-de p. 84 (F36) | vendor |
| flue gas damper, run time exceeded | clapet de fumées, durée d'enclenchement maximale dépassée | maximale Laufzeit der Abgasklappe überschritten | WTC p. 90, 93 | vendor | WTC-de p. 82, 85 (W48, F48) | vendor |
| input H2; lockout input; condensate lifting unit | entrée H2; verrouillage brûleur; dispositif de relevage des condensats | Eingang H2; Brennersperr-Funktion; Kondensathebeeinrichtung | WTC p. 90, 93 | vendor | WTC-de p. 47 (P 17), 82, 85 (W24, F49) | vendor |
| data record error (boiler, burner); supply out of tolerance; reset too often | erreur de transmission des données (chaudière, brûleur); alimentation électrique hors tolérances; déverrouillée trop fréquemment | Datensatz-Fehler (Brennwertkessel, Brenner); Spannungsversorgung außerhalb Toleranz; zu oft entriegelt | WTC p. 93 | vendor | WTC-de p. 85 (F51 to F55) | vendor |
| automat; operating unit (of the boiler) | électronique chaudière (WCM-CPU); tableau de commande chaudière (WCM-CUI) | Kesselelektronik WCM-CPU; Kesselschaltfeld WCM-CUI | WTC p. 91, 93 | vendor | WTC-de p. 13, 82 (W57) | vendor |
| fault history (boiler) | mémoire de défauts | Fehlerspeicher | WTC p. 45, 88 | vendor | WTC-de p. 80 | vendor |
| fault log (system manager) | historique des défauts | Fehlerhistorie | KA p. 110 (608); FS p. 53 (P338) | vendor | KA-de p. 64, 103 (608); FS-de p. 49 (P338) | vendor |
| fault code | code défaut | Fehlercode | KA p. 110; FS p. 53; WTC p. 88 | vendor | KA-de p. 102; WTC-de p. 84 | vendor |
| device that raised (a fault) | origine | Fehlerquelle | KA p. 109, 110; FS p. 53 | vendor | KA-de p. 102; FS-de p. 49 | vendor |
| slot (of the fault history) | emplacement | Speicherplatz | no vendor term; the display numbers the faults 1 to 6 by age (WTC p. 88), a slot is a place in memory | owner | no German term; the boiler keeps the last 6 faults (WTC-de p. 80) | provisional |
| selected entry (of the fault log) | entrée sélectionnée | ausgewählter Eintrag | no vendor term; the manual says "indication de défaut 01" (KA p. 110) | owner | "Einträge" KA-de p. 102; "ausgewählt" not printed | provisional |
| fault number | numéro de défaut | Fehlernummer | no vendor term | owner | no German term | provisional |
| fault type | type de défaut | Fehlerart | no vendor term | owner | no German term | provisional |
| address of the last byte written | adresse du dernier octet écrit | Adresse des zuletzt geschriebenen Bytes | no vendor term | owner | no German term | provisional |
| error status | code défaut | Fehlercode | no vendor term for the value; "code défaut", and code 00 for a cleared fault, KA p. 110 | owner | no German term for the value; "Fehlercode" and code 00 for a cleared fault, KA-de p. 103 | provisional |
| firmware version | version du logiciel | Softwareversion | KA p. 109 (609); FS p. 52; WTC p. 47 (i 44) | vendor | WTC-de p. 45 (i 44, i 45); KA-de p. 64 (609 "Version WCM-KA") | vendor |
| major part, minor part (of the version) | partie majeure, partie mineure | Hauptteil, Nebenteil | no vendor term | owner | no German term | provisional |
| configuration | configuration | Konfiguration | KA p. 65; FS p. 36; WTC p. 48 | vendor | KA-de p. 66, 67 | vendor |
| configuration status | état de la configuration | Konfigurationsstatus | no vendor term ("status") | owner | no German term | provisional |

The 24 comments of the Wolf messages that share `wolf/broadcast` with the lots (room controller
target values and operational data, control commands, network messages) come from the official
configuration, not from the lots. They have no row here and no vendor source, and since
2026-11-18 no entry in `src/fr.yaml`: on the owner's decision they stay in English.

## German terms without a row above

Terms of `src/de.yaml` for which the glossary has no row (they come from the German manuals' own
names of parameters and values, or are needed only by the German phrasing).

| English | German | German source | German status |
|---|---|---|---|
| heating-specialist parameters | Parameter der Fachmann-Ebene | WTC-de p. 43 | vendor |
| special level in heating operation (P18) | Sonderniveau Heizbetrieb | WTC-de p. 47 (P 18) | vendor |
| service interval (P70) | Wartungsintervall | WTC-de p. 48 (P 70) | vendor |
| ignition rating (P35) | Zünddrehzahl | WTC-de p. 47 (P 35; the German names a fan speed) | vendor |
| flue gas switch-off temperature (P33) | Abschalttemperatur Abgasweg | WTC-de p. 47 (P 33) | vendor |
| maximum rating in heating, in hot-water operation (P37, P38) | maximale Leistung Heizbetrieb, Warmwasserbetrieb | WTC-de p. 47 | vendor |
| pump rating, minimum, maximum (P44, P45, P46) | Leistung drehzahlgeregelte Pumpe, minimale, maximale | WTC-de p. 48 | vendor |
| pump run-on time (P41, P42) | Pumpennachlaufzeit | WTC-de p. 47 | vendor |
| flow to return difference of the pump control (P48) | Differenztemperaturregelung Vorlauf-/Rücklauftemperatur | WTC-de p. 48 | vendor |
| flow temperature excess while the hot water is loaded (P50) | Vorlaufüberhöhung bei Warmwasserladung | WTC-de p. 48 (P 50) | vendor |
| address of the boiler (P12) | Geräteadresse | WTC-de p. 46 (P 12) | vendor |
| fan speed; set fan speed | Gebläsedrehzahl; Gebläse-Solldrehzahl | WTC-de p. 44 (i 23); "Solldrehzahl" of the fan not printed | provisional |
| fan PWM drive | PWM-Ansteuerung des Gebläses | no German term; WTC-de p. 59 has "Gebläseregler-Start PWM" | provisional |
| control variation (315): constant flow temperature, outside temperature, outside and room temperature, room temperature | Regelvariante (Regeltyp): konstante Vorlauftemperatur, außentemperaturgeführt, außentemperatur- und raumgeführt, raumgeführt | FS-de p. 48 ("Konst Vorl", "Außen gef", "Außen/Raum", "Raum gef", written out as the table of settings describes them) | vendor |
| heating circuit type | Heizkreistyp | FS-de p. 46 | vendor |
| mixer parameter | Mischerparameter | FS-de p. 58 (P425) | vendor |
| mixer-circuit pump | Mischer-Heizkreispumpe | FS-de p. 98 | vendor |
| H1 digital input | Eingang H1 | FS-de p. 51 | vendor |
| floor drying; its sensor | Estrich; Estrichfühler | FS-de p. 66 (Estrichprogramm); "Estrichfühler" not printed | provisional |
| room thermostat | Raumthermostat | FS-de p. 79 | vendor |
| outside temperature, mixed | Außentemperatur gemischt | FS-de p. 35 (P331) | vendor |
| system setpoint | Solltemperatur System | KA-de p. 59 (602); FS-de p. 35 (P337) | vendor |
| room setpoint in effect | aktuelle Raumsolltemperatur | "Raumsolltemperatur" FS-de p. 48; "in effect" not printed | provisional |
| upper, lower limit of the optimal operating range (535, 536) | obere, untere Modulationsgrenze | KA-de p. 79, 80 | vendor |
| modulation differential (538) | Abregeldifferenz | KA-de p. 82 | vendor |
| de-couple excess (551); de-couple minimum, maximum temperature (552, 553) | Weichenüberhöhung; minimale, maximale Vorlauftemperatur (Fühler B22) | KA-de p. 85, 86 | vendor |
| calorifier (buffer storage) excess (561) | Pufferüberhöhung | KA-de p. 87 | vendor |
| primary sensor B24 of the plate exchanger | Fühler Plattenwärmetauscher primär B24 | KA-de p. 14 | vendor |
| summer time, start and end (593, 594) | Sommerzeit Start, Ende | KA-de p. 63, 98 | vendor |
| reduced hot-water setpoint (573) | Absenk Warmwasser-Solltemperatur | KA-de p. 89 | vendor |
| maximum hot-water temperature (574) | maximale Warmwassertemperatur | KA-de p. 90 | vendor |
| start time and day of the legionella protection (579, 581) | Legionellen Zeitpunkt; Legionellenschutzfunktion (Wochentag) | KA-de p. 94, 95 | vendor |
| circulation return temperature setpoint | Rücklauftemperatur Zirkulation | FS-de p. 92 (P610) | vendor |
| heat demand released (from a room unit) | Heizkreis-Freigabe | WTC-de p. 47 (P 16) | vendor |
| event counters; ignitions; mains switch-ons; resets; shut-offs | Ereigniszähler; Zündungen; Netz-Einschaltungen; Resets; Abschaltungen | no German term; firmware counters, not a manual notion | provisional |
| clock (of the room unit) | Uhr | no German term ("Uhrzeit" KA-de p. 98) | provisional |
| request state; modulation demand | Anforderungsstatus; Modulationsanforderung | no German term; the telegram is not described | provisional |
| byte n, meaning not established | n. Byte, Bedeutung nicht ermittelt | not a manual notion | provisional |
| read only: seen to be the setting of room unit 1, written through 35.w.fs1 | nur lesbar: beobachtet als Einstellung der Fernbedienstation 1, geschrieben über 35.w.fs1 | not a manual notion | provisional |
| check byte of the block (EEPROM) | Prüfbyte des Blocks | not a manual notion | provisional |
| holiday registers read in one telegram, distributed to … | in einem Telegramm gelesen, verteilt auf … | not a manual notion | provisional |
| historical name | der Name ist historisch | not a manual notion | provisional |
| power request (of the cascade manager) | Leistungsanforderung | no German term ("Leistungssollwert (Kaskadenbetrieb)" WTC-de p. 44) | provisional |

## Dutch terms

Glossary of `src/nl.yaml` (2026-12-14): one row per term, apart from the French and German
columns above, so that no status there says anything about a Dutch term. Dutch status `vendor`:
the term is printed in a Dutch edition of a vendor manual (refs ending in `-nl`, cited by
printed page). Dutch status `provisional`: no Dutch manual at hand gives the term; the proposal
is ordinary Dutch heating or computing vocabulary and has not been read by a Dutch-speaking
reader. No Dutch term is `owner`: the owner does not read Dutch.

The five Dutch editions were read on 2026-12-14 in the public copies on the vendor's web site
(the Dutch documents end in `07`). They are written in the vendor's Belgian Dutch:
"vertrektemperatuur" and "teruglooptemperatuur" (not "aanvoer-" and "retourtemperatuur"),
"stookkring" (not "cv-groep"), "evenwichtsfles" for the hydraulic separator, "condensatieketel"
for a boiler of the cascade. The file follows the manuals. Lines with translation debris in
the manuals (German left in KA-nl p. 66, misspelt menu words such as "Caskade" or "Staandard",
the abbreviation "Ketel-MK verk." beside "verh.") were not used; a term is taken from a section
heading or a parameter table. One inconsistency: KA-nl p. 59 names B22 the primary and B24 the
secondary sensor of the plate exchanger, against the drawings and legends of KA-nl p. 14 to 16
(B22 secondary, B24 primary, as in the German and French editions); the file follows p. 14.
The note "read only: seen to be the … of room unit 1, written through 35.w.fs1" ("alleen
leesbaar: gezien als … van afstandsbedieningseenheid 1, geschreven via 35.w.fs1") is plain
wording about the fork's definitions, not a heating term, and makes no string provisional, as
in the German count.

**Review by a Dutch-speaking reader (2026-12-14).** The reporter of `aghulas/weishaupt-ebus#2`,
a Dutch-speaking reader, compared the WTC-OB strings with OB-nl and proposed corrections in
`aghulas/ebusd-configuration#2` (one commit, 24 strings of `src/nl.yaml`, not merged yet). The
terms taken from the manual were checked here against the same public copy of OB-nl and
are printed there as the pull request gives them: P 10 "Toestelconfiguratie" (p. 46), P 40
"Pompwerkingsstand verwarming", "0: Pompnalooptijd", "1: Continue werking van de pomp" and P 41
"Pompnalooptijd verwarming" (p. 48), P 49 "Traagheid verschiltemperatuurregeling" (p. 49),
i 48 "Teller vlamuitval" (p. 45); the rows below give them. The other changes are wording:
"de servicetool" (gender, 15 A-parameter strings), "vertrektemperatuur boven de grenswaarde",
"het display toont de waarde negatief" (P 51, P 53); no manual prints them, so their rows keep
their status, `provisional` where they were. The reader found the rest of the WTC-OB strings to use the
manual's own terms, and left "ontstekingstoerental" (WTC-GB P 35, as WTC-nl prints it). The
rows below already read as the pull request; the file on `weishaupt` keeps the old wording
until it is merged. Only the WTC-OB strings were reviewed: no term of another file changes
status.

| English (as the lots write it) | Dutch | Dutch source | Dutch status |
|---|---|---|---|
| system manager (WCM-KA) | cascademanager | KA-nl p. 1, 18 | vendor |
| room unit (WCM-FS) | afstandsbedieningseenheid | FS-nl p. 1; FSU-nl p. 1 | vendor |
| heating module (WCM-EM) | uitbreidingsmodule | FS-nl p. 1; KA-nl p. 10 | vendor |
| boiler; WTC (in the cascade) | ketel; condensatieketel | KA-nl p. 18, 76; WTC-nl p. 44 (P 12) | vendor |
| first boiler, second boiler | eerste, tweede condensatieketel | KA-nl p. 18; WTC-nl p. 44 ("1ste toestel bij cascade") | vendor |
| cascade | cascade | KA-nl p. 18 | vendor |
| boiler sequence; running time of the change-over | ketelvolgorde; wisseltijd, looptijd | KA-nl p. 62, 76 to 78 (531 to 534) | vendor |
| power controller; factor 1/P; factor I | vermogenregelaar; 1/P-factor; I-factor | KA-nl p. 84, 85 | vendor |
| upper, lower limit of the optimal operating range (535, 536) | bovenste, onderste modulatiegrens | KA-nl p. 79, 80 | vendor |
| modulation differential (538) | regeldifferentieel | KA-nl p. 18, 82 | vendor |
| blocking time (537) | spertijd | KA-nl p. 18, 81 | vendor |
| heat source | warmtegenerator | WTC-nl p. 45 (heading of P 30 to P 38) | vendor |
| heating circuit; heating circuit type | stookkring; stookkringtype | KA-nl p. 10, 52; FS-nl p. 46 | vendor |
| heat demand | warmtevraag | WTC-nl p. 42; KA-nl p. 54 | vendor |
| temperature; temperature difference | temperatuur; temperatuurverschil | OB-nl p. 47 (P 35) | vendor |
| setpoint | gewenste waarde; gewenste … temperatuur | WTC-nl p. 40; KA-nl p. 38, 39 | vendor |
| flow temperature; actual; flow setpoint | vertrektemperatuur; actuele; gewenste vertrektemperatuur | KA-nl p. 39; FS-nl p. 27 | vendor |
| maximum, minimum flow temperature | maximale, minimale vertrektemperatuur | KA-nl p. 54; WTC-nl p. 45 | vendor |
| requested (flow setpoint, flow temperature) | gevraagde | none | provisional |
| limit (maximum flow temperature limit; flow temperature above its limit, F12 / W12) | begrenzing; boven de grenswaarde | none ("beperkt" KA-nl p. 54; the fault table of OB-nl p. 100 prints "> 95 °C") | provisional |
| return temperature; flue gas temperature; boiler temperature | teruglooptemperatuur; rookgastemperatuur; keteltemperatuur | WTC-nl p. 42, 43; KA-nl p. 93 | vendor |
| outside temperature; weighted over time; mixed; outside sensor | buitentemperatuur; gedempt; gemengd; buitenvoeler | KA-nl p. 32, 59; FS-nl p. 35 | vendor |
| room temperature; normal, setback | ruimtetemperatuur; normale, verlaagde | KA-nl p. 38 | vendor |
| frost protection; its room setpoint; outside limit | vorstbeveiliging; ruimtevorsttemperatuur; vorstgrens | KA-nl p. 42, 56; WTC-nl p. 45 | vendor |
| summer / winter changeover | zomer/winter-omschakeling | KA-nl p. 43 | vendor |
| steepness of the heating curve | steilheid van de stookcurve | KA-nl p. 40; OB-nl p. 47 (P 22) | vendor |
| optimised switch-on; its lead time | aanschakeloptimalisatie; voorprogrammering | KA-nl p. 57 | vendor |
| boiler boost offset | ketel-mengkringverhoging | FS-nl p. 57 | vendor |
| control variation (315): constant flow temperature, outside temperature, outside and room temperature, room temperature | regelvariante: constante, weersafhankelijke, weersafhankelijke en ruimtegestuurde, ruimtegestuurde regeling | FS-nl p. 48 ("Cons. Vert.", "Buit.gest.", "Buit/Ruim.", "Ruimte gel", written out as the table of settings describes them) | vendor |
| mixer parameter; mixer-circuit pump | mengkraanparameter; mengkraan-stookkringpomp | FS-nl p. 58, 98 | vendor |
| input H1; room thermostat; floor drying | ingang H1; ruimtethermostaat; dekvloer | KA-nl p. 62; FS-nl p. 79, 66 | vendor |
| floor-drying sensor, temperature | dekvloervoeler, dekvloertemperatuur | none | provisional |
| system setpoint | gewenste systeemtemperatuur | KA-nl p. 59, 82 | vendor |
| room setpoint in effect | actuele gewenste ruimtetemperatuur | none | provisional |
| operating mode; operating phase | werkingsstand; bedrijfsfase | KA-nl p. 37; WTC-nl p. 42 (i 10) | vendor |
| status (of a boiler); status byte; configuration status | status; statusbyte; configuratiestatus | none | provisional |
| state (of a pump, an input) | toestand | KA-nl p. 59 | vendor |
| broadcast by; exchange (room unit / heating module) | verzonden door; gegevensuitwisseling | none | provisional |
| burner load; current; minimum, maximum | brandervermogen, vermogen; actueel; minimaal, maximaal | WTC-nl p. 42 (i 11), 45 (P 36, 37), 54 | vendor |
| current burner modulation | actuele modulatiegraad | KA-nl p. 18 | vendor |
| ionisation signal | ionisatiesignaal | WTC-nl p. 42 (i 32) | vendor |
| pump with speed control; set speed; pump speed | pomp met toerentalregeling; gewenst toerental; pomptoerental | WTC-nl p. 46, 85 (i 22); FS-nl p. 36, 45 ("PWM-pomp") | vendor |
| fan speed | ventilatortoerental | WTC-nl p. 42 (i 23) | vendor |
| set fan speed; fan PWM drive | gewenst ventilatortoerental; PWM-sturing van de ventilator | none ("Start ventilatorregelaar PWM" WTC-nl p. 58) | provisional |
| burner operating hours; burner starts | werkingsuren brander; branderstarts | WTC-nl p. 43 (i 42, 43) | vendor |
| since the last service | tijd sinds het laatste onderhoud | WTC-nl p. 43 (i 46); OB-nl p. 45 (i 45) | vendor |
| maintenance counter; hours with mains on | onderhoudsteller; uren onder netspanning | none | provisional |
| info value | installatiewaarde | WTC-nl p. 42 | vendor |
| heating-specialist parameters | parameters van het vakmanmenu | WTC-nl p. 41 | vendor |
| the parameters of the WTC-GB (P 12 to P 70) | toesteladres, speciaal niveau verwarming, ontstekingstoerental, uitschakeltemperatuur rookgasweg, maximaal vermogen verwarming / warm water, pompnalooptijd, verschiltemperatuurregeling, temperatuurverhoging vertrek warmwaterlading, onderhoudsinterval | WTC-nl p. 44 to 47 | vendor |
| the parameters of the WTC-OB (P 10 to P 78) | toestelconfiguratie, rookgasklep, functie variabele uitgang, functie ingang, gebouwtype, buitenvoeler-correctie, installatievorstbeveiliging, schakeldifferentieel vertrektemperatuur, uitstel van de branderstart, brandervermogen trap 1 / 2, werkingsmodus, minimale installatiedruk, pompwerkingsstand verwarming (0 pompnalooptijd, 1 continue werking van de pomp), pompnalooptijd verwarming, pompvermogen, optimalisatie regeling evenwichtsfles, traagheid verschiltemperatuurregeling, verlaging warm water in verlaagde werking, nalooptijd circulatiepomp, tijd naventilatie, hysterese ontsteking, eBus-voeding, ventilatortoerental trap 1 / 2 | OB-nl p. 46 to 49 (P 10 p. 46; P 40, P 41 p. 48; P 49 p. 49) | vendor |
| manufacturer parameter of the vendor tool | fabrikantparameter van de servicetool | none | provisional |
| de-couple sensor B22; hydraulic separator | evenwichtsflesvoeler; evenwichtsfles | KA-nl p. 10; WTC-nl p. 43 (i 39) | vendor |
| plate exchanger, secondary side (B22); primary sensor B24 | voeler platenwarmtewisselaar secundair; primair | KA-nl p. 14 | vendor |
| de-couple excess (551); minimum, maximum temperature (552, 553) | temperatuurverhoging evenwichtsfles; minimale, maximale vertrektemperatuur (voeler B22) | KA-nl p. 85 to 87 | vendor |
| calorifier excess (561); switching differential of the calorifier (562) | temperatuurverhoging buffervat; bufferschakeldifferentieel | KA-nl p. 88 | vendor |
| domestic hot water; sensor B3; setpoint; configured | warm water (WW); warmwatervoeler B3; gewenste warmwatertemperatuur; ingestelde | KA-nl p. 10, 90; WTC-nl p. 40 | vendor |
| reduced hot-water setpoint (573); maximum hot-water temperature (574) | verlaagde gewenste warmwatertemperatuur; maximale warmwatertemperatuur | KA-nl p. 90, 91 | vendor |
| priority of the hot water loading; with priority, in parallel, sliding | prioriteit warmwaterlading; voorrang, parallel, glijdend | FS-nl p. 56 | vendor |
| hot water exceed temperature | warmwaterverhoging | KA-nl p. 93 | vendor |
| switching differential | schakeldifferentieel | KA-nl p. 92; WTC-nl p. 46 (P 51) | vendor |
| maximum hot water loading time | maximale warmwaterlaadtijd | KA-nl p. 94 | vendor |
| legionella protection; its setpoint; start time; day | legionellenbeschermingsfunctie; gewenste antilegionellen-temperatuur; legionellen tijdstip; weekdag | KA-nl p. 96, 97 | vendor |
| circulation pump; its running time; circulation return temperature | circulatiepomp; looptijd; teruglooptemperatuur circulatie | KA-nl p. 98, 99; FS-nl p. 92 | vendor |
| heating program; slot of a heating program | stookprogramma; verwarmingsfase | FS-nl p. 31; KA-nl p. 46; FSU-nl p. 40 | vendor |
| hot-water program; circulation program | WW-programma; circulatieprogramma | KA-nl p. 63, 101 | vendor |
| slot (hot-water and circulation programs, bare slots) | tijdvenster | none | provisional |
| stored in the room unit | opgeslagen in de afstandsbedieningseenheid | none | provisional |
| Monday … Sunday | maandag … zondag | KA-nl p. 45, 63 | vendor |
| holiday period; temperature level | vakantieperiode; vakantie-temperatuurniveau | KA-nl p. 43, 44 | vendor |
| date; time; day of the week; summer time, start and end | datum; tijdstip; weekdag; zomertijd start, einde | KA-nl p. 29, 63 | vendor |
| day of the month; month; year; hour, minute, second | dag van de maand; maand; jaar; uur, minuut, seconde | none | provisional |
| clock (of the room unit) | klok | none | provisional |
| percent | procent | none | provisional |
| off, on | uit, aan | KA-nl p. 60, 62 | vendor |
| fault; warning; fault code | fout; waarschuwing; foutcode | WTC-nl p. 12, 84, 86 to 89 | vendor |
| the fault texts of the WTC-GB (F11 to W57) | as printed in the fault table | WTC-nl p. 86 to 89 | vendor |
| safety temperature limiter (eSTL) | veiligheidstemperatuurbegrenzer (eSTB) | WTC-nl p. 42 (i 30), 88 (F30) | vendor |
| fault history (boiler); fault log (system manager); device that raised a fault | foutgeheugen; foutenhistoriek; foutbron | WTC-nl p. 84; OB-nl p. 100; KA-nl p. 104 | vendor |
| slot, entry (of the fault history); selected entry | plaats, vermelding; geselecteerde vermelding | none | provisional |
| fault number; fault type; fault counters | foutnummer; fouttype; foutentellers | none | provisional |
| in memory order (fault-history entries of the WTC-OB, 2026-12-14) | in geheugenvolgorde | none | provisional |
| firmware version; major, minor part | softwareversie; hoofddeel, subdeel | KA-nl p. 104; WTC-nl p. 43 / none | vendor / provisional |
| configuration | configuratie | WTC-nl p. 44 (P 10) | vendor |
| bytes, addresses, request state, modulation demand, power request, event counters, check byte, historical name | byte, adres, aanvraagstatus, modulatievraag, vermogensaanvraag, gebeurtenistellers, controlebyte, historische naam | not manual notions | provisional |
| oil boiler info values: combustion-chamber pressure, diverter valve, oil solenoid valves, combustion air temperature, oil consumption, burner run time before the fault, burner starts since the previous fault, flame losses; counter of flame losses (i48) | vuurhaarddruk, drie-weg-ventiel, stookoliemagneetventiel, verbrandingsluchttemperatuur, stookolieteller, branderlooptijd tot storing, branderstart sinds laatste fout, vlamuitval; teller vlamuitval | OB-nl p. 44, 45 (i 48), 101 | vendor |
| failed ignitions; operating statistics | mislukte ontstekingen; bedrijfsstatistiek | none | provisional |

## Polish terms

These terms are proposed by the project; they are not taken from a Polish vendor manual and have not yet been read by a Polish-speaking reader.

| English | Polish | Status |
|---|---|---|
| heating circuit | obieg grzewczy | proposed |
| direct circuit | obieg bezpośredni | proposed |
| flow temperature | temperatura zasilania | proposed |
| return temperature | temperatura powrotu | proposed |
| flow setpoint | zadana temperatura zasilania | proposed |
| setpoint | wartość zadana / zadana temperatura | proposed |
| domestic hot water (DHW), hot water | ciepła woda użytkowa (CWU) | proposed |
| hot-water load | ładowanie CWU | proposed |
| heating curve | krzywa grzewcza | proposed |
| heating curve steepness | nachylenie krzywej grzewczej | proposed |
| setback | obniżenie / tryb obniżony | proposed |
| frost protection | ochrona przed zamarzaniem | proposed |
| room unit | moduł pokojowy | proposed |
| heating module, extension module | moduł rozszerzający | proposed |
| system manager, cascade manager | menedżer systemu / menedżer kaskady | proposed |
| cascade | kaskada | proposed |
| boiler | kocioł | proposed |
| boiler automat | automat kotła | proposed |
| burner | palnik | proposed |
| burner load, rating | moc palnika, moc | proposed |
| modulation | modulacja | proposed |
| sensor | czujnik | proposed |
| outside sensor | czujnik zewnętrzny | proposed |
| mixer | zawór mieszający | proposed |
| diverter valve | zawór przełączający | proposed |
| circulation pump | pompa cyrkulacyjna | proposed |
| pump run-on | wybieg pompy | proposed |
| hydraulic separator, de-couple | sprzęgło hydrauliczne, sprzęgło | proposed |
| plate exchanger | wymiennik płytowy | proposed |
| calorifier, storage tank | zasobnik | proposed |
| buffer | bufor | proposed |
| switching differential | histereza | proposed |
| excess (temperature boost) | podwyższenie | proposed |
| fault | usterka | proposed |
| warning | ostrzeżenie | proposed |
| fault history | pamięć błędów | proposed |
| fault log | historia usterek | proposed |
| heating program | program grzewczy | proposed |
| heating phase | faza grzewcza | proposed |
| time slot | przedział czasowy | proposed |
| operating phase | faza pracy | proposed |
| prepurge / post-purge | przewietrzanie wstępne / końcowe | proposed |
| flue gas, flue-gas damper | spaliny, klapa spalin | proposed |
| air pressure switch | presostat powietrza | proposed |
| condensate lifting unit | pompka kondensatu | proposed |
| screed drying | suszenie jastrychu | proposed |
| legionella protection | ochrona przed legionellą | proposed |
| heating-specialist parameters | parametry serwisowe | proposed |
| info value | wartość informacyjna | proposed |
| holiday | urlop | proposed |
| standby | czuwanie | proposed |
| on / off | zał. / wył. | proposed |
| hypothesis, not established | hipoteza, nieustalona | proposed |

## Italian terms

These terms are proposed by the project, not taken from an Italian vendor manual, and not yet read by an Italian-speaking reader.

| English | Italian | Status |
|---|---|---|
| heating circuit | circuito di riscaldamento | proposed |
| flow temperature | temperatura di mandata | proposed |
| return temperature | temperatura di ritorno | proposed |
| flue gas temperature | temperatura fumi | proposed |
| outside temperature | temperatura esterna | proposed |
| room temperature | temperatura ambiente | proposed |
| setpoint | setpoint | proposed |
| domestic hot water (DHW), hot water | acqua calda sanitaria (ACS) | proposed |
| hot-water load(ing) | carica ACS | proposed |
| heating curve | curva climatica | proposed |
| steepness / gradient of the heating curve | pendenza della curva climatica | proposed |
| setback | funzionamento ridotto / ridotto | proposed |
| frost protection | protezione antigelo | proposed |
| room unit | unità ambiente | proposed |
| extension module, heating module | modulo di espansione | proposed |
| system manager | gestore di sistema | proposed |
| cascade manager | gestore di cascata | proposed |
| cascade | cascata | proposed |
| boiler | caldaia | proposed |
| boiler automat | automatismo caldaia | proposed |
| burner | bruciatore | proposed |
| burner load / rating | potenza bruciatore | proposed |
| burner starts | avviamenti bruciatore | proposed |
| burner stage | stadio | proposed |
| modulation | modulazione | proposed |
| sensor | sonda | proposed |
| mixer | miscelatrice | proposed |
| circulation pump | pompa di ricircolo | proposed |
| pump run-on | postcircolazione pompa | proposed |
| hydraulic separator, de-couple | separatore idraulico, separatore | proposed |
| plate exchanger | scambiatore a piastre | proposed |
| calorifier / storage tank | bollitore | proposed |
| buffer | accumulo | proposed |
| fault history | memoria guasti | proposed |
| fault log | registro guasti | proposed |
| fault | guasto | proposed |
| warning | avviso | proposed |
| heating program | programma di riscaldamento | proposed |
| time slot | fascia oraria | proposed |
| heating phase | fase di riscaldamento | proposed |
| operating phase | fase di funzionamento | proposed |
| prepurge / post-purge | preventilazione / postventilazione | proposed |
| flue-gas damper | serranda fumi | proposed |
| air pressure switch | pressostato aria | proposed |
| diverter valve | valvola deviatrice | proposed |
| legionella protection | protezione antilegionella | proposed |
| screed drying | asciugatura massetto | proposed |
| condensate lifting unit | pompa di sollevamento condensa | proposed |
| heating-specialist parameters | parametri del tecnico | proposed |
| vendor tool | strumento del costruttore | proposed |
| read only | sola lettura | proposed |
| hypothesis, not established | ipotesi, non accertata | proposed |

## Coverage of `src/nl.yaml`

At `weishaupt` (local, 2026-12-14): 606 comment strings of the lot files, all with a key, none
left over (the key check runs strictly: upstream has no `nl.yaml`). The oil boiler file has
vendor terms too, unlike in German: the Dutch WTC-OB manual was read.

| Kind | Strings | Vendor terms only | Provisional |
|---|---|---|---|
| Written by hand | 337 | 233 | 104 |
| Patterned (program slots, fault-history slots) | 269 | 126 | 143 |
| All | 606 | 359 | 247 |

Unchanged by the review of 2026-12-14 (`aghulas/ebusd-configuration#2`, pending): no string
changes class. Of its 24 strings, 6 take the manual's terms (P 10, P 40, P 41, P 49, the
flame-loss counter, the first operating-statistics block) and 18 change only the wording (P 51,
P 53, the 15 A parameters, the F12 / W12 counters). The 5 with a vendor term before keep only
vendor terms; the others keep a provisional term (servicetool, grenswaarde, foutentellers,
mislukte ontstekingen in the operating-statistics block). Still 19 provisional term rows in
"Dutch terms".

The 126 patterned vendor strings are the heating-program slots ("verwarmingsfase"). The
hot-water and circulation slots use "tijdvenster", the fault-history slots of the WTC-GB
"plaats" and the 32 entries of the WTC-OB "vermelding", all provisional. Keys are global and
upstream has no Dutch file: every key of `nl.yaml` that equals a comment of another file
translates it in the `-nl` archive (counted in `docs/i18n.md`, section 10).


## Coverage of `src/de.yaml`

At `weishaupt` (local, 2026-12-14): 493 comment strings of the lots, all with a key. Eight keys
were already in the upstream file (date, hour, hours, minutes, outside temperature, seconds,
temperature, time); their upstream values are kept. The fork adds 485 keys at the end of the
file. Keys are global: three of them also match comments of other files, "return temperature"
and "room temperature" (Vaillant files) and "percent" (`wolf/08..hc.csv`), which get the same
German.

| Kind | Strings | Vendor terms only | Provisional |
|---|---|---|---|
| Upstream keys kept | 8 | | |
| Written by hand | 248 | 145 | 103 |
| Patterned (program slots, fault-history slots) | 237 | 126 | 111 |
| All | 493 | 271 | 214 |

On branch `wtc-ob-first-file` of the fork (2026-12-14, not on `weishaupt`), the oil boiler file
`08.w.ob.HW5103` adds 80 hand-written keys and 32 patterned ones (fault-history entries), all
provisional: the German manual of the WTC-OB was not read. Its terms are kept here, outside the
table that `scripts/release.sh` counts, until the branch lands: Parameter der Fachmann-Ebene,
Herstellerparameter, Brennerstufe, Gebläsedrehzahl Stufe 1 / 2, Nachspülzeit, Brenner-Taktsperre,
hydraulische Weiche (the parameters); Betriebsstatistik, Fehlzündungen, Flammenausfälle,
Ölverbrauch, Feuerraumdruck, Umschaltventil, Öl-Magnetventile, Verbrennungslufttemperatur,
Eintrag (statistics and fault history). When the branch lands, they become rows of the table
above, status provisional.
Since 2026-12-14 the patterned history entries of the oil boiler say that they are numbered in
memory order ("entry {n}, in memory order": « entrée {n} dans l'ordre de la mémoire »,
"Eintrag {n} in Speicherreihenfolge", "vermelding {n} in geheugenvolgorde"), and so does the
comment of `FaultHistoryPointer`; the German and Dutch wording is provisional, the French follows
the accepted « mémoire de défauts » and « entrée ».

The 126 patterned vendor strings are the heating-program slots ("Heizphase", FSU-de p. 39). The
hot-water and circulation slots use "Zeitfenster" and the fault-history slots "Speicherplatz",
both provisional. A provisional German term stays in the `-de` archive and is named in its
notice, as the French ones were.

## Coverage of `src/fr.yaml`

At `weishaupt-L` (local, 2026-11-18, after lot K): 298 comment strings in the files of the lots
and `wolf/broadcast`, 274 of them of the lots (`scripts/i18n-keys.py`), all 274 with a key.

| Kind | Strings | Vendor terms only | Accepted by the owner | Provisional | Left in English |
|---|---|---|---|---|---|
| Written by hand, lots | 142 | 109 | 33 | 0 | |
| Patterned (program slots, fault-history slots) | 132 | 84 | 48 | | |
| Wolf messages of the broadcast file | 24 | | | | 24 |
| All | 298 | 193 | 81 | 0 | 24 |

The 48 patterned strings accepted by the owner are the 42 "stored in the room unit" slots and
the 6 fault-history slots. The seven fault-counter message comments of lot J ("fault counters,
numbers 57 to 51" …) and the first-answer-byte comment, written after the list below was first
made, were put to the owner on 2026-11-18 and accepted as written, so their terms are now
`owner`. Lot K (the five boiler information-value reads, added 2026-11-18) pairs a vendor
temperature term with the "valeur d'information iNN" wording; that wording was put to the
owner on 2026-11-18 and accepted, so the five strings are `owner` and no lot has a provisional
string left. The first-answer-byte comment is no longer
specific to lot J: on 2026-11-18 the field was folded into the shared base model `memr`, so it
is one comment carried by every memory read (fault history, counters, live values, fault
counters), and its wording was generalised from "all counters read 0" to "the data read 0". The
Wolf messages are left in English on the
owner's decision of 2026-11-18; the key check does not expect a key for them.

Since that count: 277 strings and keys with release 0.4.2 (three boiler information values),
278 with the changes of lot A of 2026-11-18 (release 0.5.0). There the two strings of the
former `DHWOperationMode` ("hot water operating mode", "domestic hot water operating mode")
left, and three came: the two comments of `DHWLoadingPriority` (rows "priority of the hot
water loading" and "with priority, in parallel, sliding") and the comment of the outside
temperature of `HcMode`, which says that a module without outside sensor answers -100.0
(rows "outside temperature", "outside sensor", "heating module"). All three are made of
vendor terms only; none is provisional. The owner read the three as published and kept them
on 2026-11-18.

## To validate

Proposals written where the sources did not settle a term or a choice. Each is in `src/fr.yaml`
or in the scripts as proposed; tick a line when the owner has accepted it, or replace the
proposal. "Why" says what the manuals lack.

The owner went through the list on 2026-11-18. A ticked line is accepted as written, or as
changed where the line says so; an unticked line was not put to the owner.

### Comments written by hand

| | English string | French proposal | Why the sources did not settle it | Alternative |
|---|---|---|---|---|
| [x] | requested flow setpoint | consigne de température départ demandée | no manual has a word for "requested"; nearest label "Temp Cons syst" (FS p. 36) | consigne de température du système |
| [x] | flow temperature the heating circuit requests from the heat source | température de départ demandée par le circuit de chauffage au générateur de chaleur | same; the boiler manual calls its side "Demande de chaleur maximale" (WTC p. 46) | demande de chaleur du circuit de chauffage (température de départ) |
| [x] | maximum flow temperature limit | limite de la température de départ maximale | the manuals have "température de départ maximale" only, no separate limit | température de départ maximale |
| [x] | room-controller / heating-module exchange | échange entre commande à distance et module d'extension | device names are the vendor's, the message itself is not described | dialogue commande à distance / module d'extension |
| [x] | switching differential of the calorifier | différentiel de commutation du stock tampon | "calorifier" is paired with "stock tampon" in one place only (WTC-en p. 25, WTC p. 30); no parameter has the range of the register | différentiel de commutation du préparateur ECS |
| [x] | flow temperature (info value i35) | température de départ (valeur d'information i35) | the Info menu (WTC p. 46) shows "T° départ"; "valeur d'information" for an "i" value was not read in a manual | température de départ (i35) |
| [x] | return temperature (info value i37) | température retour (valeur d'information i37) | the Info menu (WTC p. 47) shows "Température retour"; same wording question as i35 | température retour (i37) |
| [x] | flue gas temperature (info value i31) | température des fumées (valeur d'information i31) | the Info menu (WTC p. 46) shows "T° fumées"; same wording question as i35 | température des fumées (i31) |
| [x] | outside temperature (info value i33) | température extérieure (valeur d'information i33) | the Info menu (WTC p. 46) shows "Température extérieure"; same wording question as i35 | température extérieure (i33) |
| [x] | domestic hot water temperature (info value i34) | température ECS (valeur d'information i34) | the Info menu (WTC p. 46) shows "Température ECS"; same wording question as i35 | température ECS (i34) |
| [x] | hydraulic separator temperature (info value i39) | température de la bouteille casse-pression (valeur d'information i39) | the Info menu (WTC p. 47) shows "T° bouteille"; "bouteille casse-pression" is the owner's choice (line above) and "valeur d'information" the owner-accepted pattern; accepted by the owner on 2026-11-18 | température de bouteille (i39) |
| [x] | WCM-CPU software version (info value i44) | version du logiciel WCM-CPU (valeur d'information i44) | the Info menu (WTC p. 47) shows "Version du logiciel WCM-CPU"; "version du logiciel" is the vendor's, "valeur d'information" the owner-accepted pattern; accepted by the owner on 2026-11-18 | version du logiciel de l'électronique chaudière (i44) |
| [x] | WCM-CUI software version (info value i45) | version du logiciel WCM-CUI (valeur d'information i45) | the Info menu (WTC p. 47) shows "Version du logiciel WCM-CUI"; same basis as i44 | version du logiciel du tableau de commande (i45) |
| [x] | status byte | octet d'état | not a manual notion | octet de statut |
| [x] | boiler status broadcast by the WTC | état de la chaudière diffusé par la WTC | not a manual notion | état de la chaudière émis par la WTC |
| [x] | configuration status | état de la configuration | the manuals have "configuration" and "Config …" labels, no status | configuration |
| [x] | error status, 0 when no error is pending | code défaut, 0 en l'absence de défaut (changed by the owner; the proposal was "état de défaut, 0 en l'absence de défaut") | no such value in the manuals; code 00 is a cleared fault there (KA p. 110) | none left |
| [x] | firmware version, major part / minor part | version du logiciel, partie majeure / partie mineure | "version du logiciel" is the vendor's; the split is not in the manuals | version du logiciel, numéro majeur / numéro mineur |
| [x] | hours with mains on | heures sous tension | the manuals have the burner counter only | heures de mise sous tension |
| [x] | operating hours, burner hours and burner starts | heures de fonctionnement, heures brûleur et démarrages brûleur | no counter of operating hours apart from the burner's (WTC p. 47) | heures sous tension, heures brûleur et démarrages brûleur |
| [x] | fault number | numéro de défaut | the manual says "Code défaut" and "Code d'alarme"; the field serves both | numéro du code (défaut ou alarme) |
| [x] | fault history: address of the last byte written | mémoire de défauts : adresse du dernier octet écrit | internal of the automat, not in the manuals | mémoire de défauts : pointeur d'écriture |
| [x] | selected fault-log entry (0 = most recent) | entrée sélectionnée de l'historique des défauts (0 = la plus récente) | the manual says "indication de défaut 01" for an entry (KA p. 110) | indication de défaut sélectionnée (0 = la plus récente) |
| [x] | fault code of the selected entry | code défaut de l'entrée sélectionnée | follows the line above | code défaut de l'indication sélectionnée |
| [x] | fault type of the selected entry | type de défaut de l'entrée sélectionnée | no "type" of a fault in the manuals | nature du défaut de l'entrée sélectionnée |
| [x] | device that raised the selected entry | origine du défaut de l'entrée sélectionnée | "origine" is the vendor's (KA p. 109); "entry" is not | appareil à l'origine de l'entrée sélectionnée |
| [x] | percent | pour cent | the manuals print the sign only | pourcentage |
| [x] | fault counters, numbers `<a>` to `<b>` (the seven lot-J reads) | compteurs de défauts, numéros `<a>` à `<b>` | no vendor term; the manuals list the fault codes, not counters of them | compteurs par code défaut |
| [x] | first answer byte: 0, or the number of bytes asked for when the data read 0 | premier octet de la réponse : 0, ou le nombre d'octets demandés quand les données sont lues à 0 | not a manual notion | none |

The two lines above were added after the owner's first pass, once lot J existed, and put to
the owner on 2026-11-18 as well; both accepted as written.

Added on 2026-11-19 with the heat demand lot (`weishaupt-N`) and put to the owner the same day:
accepted as proposed, except "modulation demand", where the owner chose the alternative.

| | English string | French proposal | Why the sources did not settle it | Alternative |
|---|---|---|---|---|
| [x] | heat demand of the cascade manager to the first boiler (second boiler) | demande de chaleur du manager de cascade à la première (seconde) chaudière | vendor terms only ("demande de chaleur" KA p. 57, device names KA p. 18); the telegram itself is not described | demande de chaleur transmise par le manager de cascade à la première chaudière |
| [x] | heat demand of the room unit to the cascade manager | demande de chaleur de la commande à distance au manager de cascade | same | demande de chaleur transmise au manager de cascade |
| [x] | requested flow temperature | température de départ demandée | "requested" as in the accepted "consigne de température départ demandée" | consigne de départ demandée |
| [x] | modulation demand | demande de modulation (chosen by the owner; the proposal was "consigne de degré de modulation") | "degré de modulation" is the vendor's (KA p. 109); the service tool's label is "setpoint mod. degree" | consigne de degré de modulation |
| [x] | request state, values not established | état de la demande, valeurs non établies | not a manual notion | octet d'état de la demande |
| [x] | second byte / fifth and sixth byte / ninth byte, meaning not established | deuxième octet / cinquième et sixième octets / neuvième octet, signification non établie | not a manual notion | octet n, signification inconnue |
| [x] | control variation of the heating circuit (parameter 315): 0 constant flow temperature, 1 outside temperature | variante de régulation du circuit de chauffage (paramètre 315) : 0 température de départ constante, 1 en fonction de la température extérieure | the manual names the parameter "Ty régul" and its settings "Const. Dép" and "Extérieur" (FS p. 50); the comment spells them out. Accepted by the owner on 2026-11-19 (« Oui, comme proposé »). Replaced in 2.5.0 by the comment that names the four values (see "Value labels of the control variation") | « … : 0 Const. Dép, 1 Extérieur » (display abbreviations) |
| [x] | request state: power requested (0x66, 0xee) or not (0x55, 0x00) from the cascade manager; 0xbb or 0x55 from a room unit | état de la demande : puissance demandée (0x66, 0xee) ou non (0x55, 0x00) par le manager de cascade ; 0xbb ou 0x55 d'une commande à distance | the telegram is not described in a manual; the codes are those of ten days of telegrams (`heat-demand`). Accepted by the owner on 2026-11-19 (« Oui, valide le libellé ») | « état de la demande, valeurs non établies » (0.5.9 to 0.5.12) |

| [x] | setback room temperature setpoint / room temperature setpoint of the frost protection, read only: seen to be the setpoint of room unit 1, written through 35.w.fs1 (`fs2`, from 0.6.0) | consigne de température ambiante réduite / hors-gel, en lecture seule : vue comme la consigne de la commande à distance 1, écrite via 35.w.fs1 | same wording as the programs of `fs2` (row below). Accepted by the owner on 2026-11-20, shown verbatim (« Oui, elles vont ») | … , à modifier sur 35.w.fs1 |
| [x] | hot water excess over its setpoint, as a temperature difference; which parameter it is is not established (`ka`, from 0.6.0) | surélévation de l'ECS au-dessus de sa consigne, en différence de température ; le paramètre correspondant n'est pas établi | "surélévation" is the KA manual's word (P576, p. 98), but the parameter is a lead only. Accepted by the owner on 2026-11-20, shown verbatim (« Oui, elles vont ») | surélévation de température ECS (the former string) |
| [x] | state of the mixer-circuit pump; start time of the legionella protection (parameter 581) (from 0.6.0) | état de la pompe du circuit mélangé ; heure de démarrage de la fonction anti-légionelle (paramètre 581) | the accepted strings without ", 1 = on" / "in quarter hours", which the new types make useless | none |

**Labels changed in 0.6.0, accepted by the owner on 2026-11-20** (« Oui, elles vont »; metadata): `ka/LegionellaStartTime`
"Legionella start time (quarter hours)" / « Heure anti-légionelle (quarts d'heure) » →
"Legionella start time" / « Heure anti-légionelle » (the value is now a time of day);
`ka/DHWExcessTemp` "Hot water exceed temperature" → "Hot water excess" (French unchanged,
« Surélévation de température ECS »).

### Patterned comments

| | English pattern | French proposal | Why | Alternative |
|---|---|---|---|---|
| [x] | hot-water program stored in the room unit, `<day>` slot `<n>` (21) | programme ECS enregistré dans la commande à distance, `<jour>`, plage horaire `<n>` | "stored" has no vendor wording | programme ECS mémorisé dans la commande à distance, … |
| [x] | circulation program stored in the room unit, `<day>` slot `<n>` (21) | programme de circulation ECS enregistré dans la commande à distance, `<jour>`, plage horaire `<n>` | same | programme de bouclage ECS … (the boiler manual says "bouclage", WTC p. 60) |
| [x] | heating program 1, `<day>` slot `<n>`, read only: seen to be the slot of room unit 1, written through 35.w.fs1 (21, `fs2` only, from 0.5.15) | programme de chauffe 1, `<jour>`, plage horaire `<n>`, en lecture seule : vue comme la plage de la commande à distance 1, écrite via 35.w.fs1 | "read only", "written through" have no vendor wording. Shown verbatim before 0.5.15 and accepted by the owner with its publication on 2026-11-20 (« Oui, publie ») | … , à modifier sur 35.w.fs1 |
| [x] | fault history slot `<n>` (6) | mémoire de défauts, emplacement `<n>` | the display numbers the faults by age (WTC p. 88); a slot is a place in memory | mémoire de défauts, défaut `<n>` |
| [x] | slot of a weekly program, all 126 program strings | plage horaire | vendor term of the system manager (KA p. 48, 106) and of the older room unit; the French screens of the WCM-FS 2.0 are not at hand | cycle (FB p. 13, 16); période |

### Wolf messages of the broadcast file (24 strings, no vendor source)

| | English strings | Decision |
|---|---|---|
| [x] | the 24 comments of the Wolf messages of `wolf/broadcast` (room controller target values and operational data, control commands, network messages) | left in English (owner, 2026-11-18): the proposals were removed from `src/fr.yaml` (`a22b797`) |

### Choices of wording where the vendor's French varies

| | Choice made | Other form in the manuals |
|---|---|---|
| [x] | "ECS" everywhere, never spelled out | "eau chaude sanitaire" (FS p. 89, once) |
| [x] | "hors-gel" | "antigel" (labels of FS and KA) |
| [x] | "programme de chauffe" | "programme de chauffage" (FS p. 83) |
| [x] | "bouteille casse-pression" | "bouteille de découplage" (WTC p. 58) |
| [x] | "anti-légionelle" (the owner's choice, 2026-11-20, « ok »: kept in all the strings) | "anti-légionnelle" (FS) |
| [x] | "circulateur" for the boiler pump, "pompe de circulation ECS" for the circulation | "pompe" (FS), "circulateur de bouclage ECS" (WTC p. 48) |
| [x] | "puissance du brûleur" for burner load | "modulation", "degré de modulation" (KA) |
| [x] | "différentiel de température" (changed by the owner; the choice was "écart de température") | "écart de température" (KA p. 97) |
| [x] | `BlockingTime`: comment of lot A corrected on 2026-11-17, French "temps de blocage avant enclenchement d'une chaudière supplémentaire de la cascade" | was "temps de blocage minimal du brûleur" |
| [x] | `BurnerServiceHours`: comment of lot E corrected to "i46" on 2026-11-17, French follows | was "i45" |

### Design choices the brief left open

| | Choice | Why | Alternative |
|---|---|---|---|
| [ ] | `weishaupt-L` is the top of `STACK` | one file no lot touches: the stack stays linear and the integration branch holds what the release compiles | apply it after the stack, outside `STACK` |
| [ ] | no `compile-fr` script in `package.json` | the check and the release pass the file to the emitter; `weishaupt-L` stays one file | add it as the prototype did |
| [x] | the 24 Wolf strings of `wolf/broadcast` stay in English (changed by the owner; they had been translated) | they are upstream's comments on Wolf devices, without a vendor source | translate them so that the file is in one language |
| [ ] | the key check counts, in `wolf/broadcast.csv`, the messages of the lots only (`LOT_BROADCAST`, default `KaStatus`); changed with the line above | the Wolf messages need no key any more | count the whole file and report 24 strings without a key |
| [ ] | a key that matches nothing fails only for a file the base ref does not have | `fr.yaml` is the fork's; upstream's `de.yaml` has 820 such keys | a list of strict files |
| [ ] | the check compiles a German tree too | `de.yaml` has 6 keys of the lot strings, the rule is "a file with keys of the lot files" | compile only the fork's own files (shorter check) |
| [ ] | languages of the release: `RELEASE_LANGS`, default `fr`; no German archive | six coincidental German words are not a translation | one archive per compiled language |
| [ ] | trial archives named `0.3.0-dev` | not to be taken for a release | none kept |
| [ ] | value lists (operating phases, on / off) are left in English in the CSV | they are what `write` and MQTT use; the emitter cannot translate them | since 2026-11-18 the entries have labels in the metadata, section "Labels of the value-list entries" |

## Short labels of the metadata

The metadata sidecar of the configuration fork (`metadata/weishaupt.toml`, branch
`weishaupt-M`) gives every message, field, menu and device a short label in English and
French. The labels are the terms of the glossary above, shortened to a name. The owner read
the whole proposal (menu trees and labels) and accepted it as written on 2026-11-18. The
French terms below have no vendor source and no row above; they are `owner` terms since
that date.

| English | French | Used for | Why no vendor term |
|---|---|---|---|
| Process values | Valeurs instantanées | menu of boiler and system manager | name of a tab of the vendor service tool, which has no French; "instantanée" is the vendor's word for an actual value (FS p. 28) |
| Statistics | Statistiques | menu of the boiler | tab of the vendor service tool |
| Boilers of the cascade | Chaudières de la cascade | menu of the system manager | block of a tab of the vendor service tool |
| Installation | Installation | device that holds the status broadcast | not a device of the vendor |
| Burner operation | Fonctionnement du brûleur | message `Operation` | name of a memory read, not a vendor notion |
| Counters | Compteurs | message `Counters` | same |
| Fault counters, block N | Compteurs de défauts, bloc N | messages `FaultCounters1` to `7` | a block is a group of one read |
| Fault N counter | Compteur du défaut N | their fields | the manuals list the codes, not counters |
| Fault history pointer | Mémoire de défauts, pointeur d'écriture | message `FaultHistoryPointer` | internal of the automat |
| Gas valve 1, 2 | Vanne gaz 1, 2 | status bits | the manual names the gas valve assembly only ("multibloc gaz", WTC p. 92) |
| Hot water pump | Pompe ECS | status bit | the manual has the circulation pump only |
| Mixer closing, opening | Vanne mélangeuse, fermeture, ouverture | bits of the room unit / module exchange | not read in a manual |
| Flame; Burner; Service; Heating | Flamme; Brûleur; Entretien; Chauffage | status bits | vendor words, used alone as the name of a bit |
| Start, End; Start enabled, End enabled | Début, Fin; Début activé, Fin activée | fields of a program slot | the display shows times, not field names |
| Heat demand of the cascade manager; Heat demand to the cascade manager | Demande de chaleur du manager de cascade; Demande de chaleur au manager de cascade | message `PowerDemand` of the boilers; of the room units | the telegram is not described; accepted by the owner on 2026-11-19 |
| Request state; Modulation demand | État de la demande; Demande de modulation | fields of `PowerDemand` | same; "Demande de modulation" chosen by the owner on 2026-11-19 (proposal "Consigne de degré de modulation") |
| Maximum modulation (optimal range); Minimum modulation (optimal range) | Modulation maximale (plage optimale); Modulation minimale (plage optimale) | messages `ModulationMax`, `ModulationMin` of the system manager (registers `ea fd`, `eb fd`, parameters 535, 536) | the service tool names them "Max. / Min. limit opt. operating range" (English only); the first labels, "Optimal range, upper / lower limit" (0.5.11), did not say on site that they limit the modulation; relabelled on the owner's « ok » of 2026-11-19. The French comments of the CSV keep "limite haute / basse de la plage de fonctionnement optimale de la cascade", a description, not a label |

Decided at the same time: the labels follow the glossary and not the abbreviations of the
displays ("Tps blocage", "Lim antigel"); the boiler information values keep their code in
brackets. Value-list entries stay untranslated in the CSV and have labels in the metadata
since 2026-11-18 (next section).

## Labels of the value-list entries

The seven value lists of the lot files have 38 entries. The name of an entry (`BurnerOff`,
`on`) is what ebusd reads, writes and publishes and is not translated; the metadata sidecar
gives each name a label in English and French (table `[values]` of
`metadata/weishaupt.toml`; the weekdays from its table `[days]`). The English label is the
name in readable words, which for the operating phases is the vendor's English (WTC-en
p. 39). The labels were proposed to the owner of the project on 2026-11-18 and accepted as
written the same day, with the form recommended for each choice. Status as in the glossary;
`owner` here carries the date 2026-11-18.

| English label | French label | List (entry) | Source | Status |
|---|---|---|---|---|
| Burner off | Brûleur arrêté | operating phase 0 (`BurnerOff`) | WTC p. 46, 89 | vendor |
| Standby check fan | Contrôle du ventilateur à l'arrêt | operating phase 1 (`StandbyCheckFan`) | WTC p. 46, 89 | vendor |
| Prepurge speed achieved | Atteindre vitesse de préventilation | operating phase 2 (`PrepurgeSpeedAchieved`) | WTC p. 46, 89, as printed | vendor |
| Prepurge | Préventilation | operating phase 3 (`Prepurge`) | WTC p. 46, 89 | vendor |
| Ignition speed achieved | Atteindre vitesse d'allumage | operating phase 4 (`IgnitionSpeedAchieved`) | WTC p. 46, 89, as printed | vendor |
| Ignition | Allumage | operating phase 5 (`Ignition`) | WTC p. 46, 89 | vendor |
| Burner in operation | Brûleur en service | operating phase 6 (`BurnerInOperation`) | WTC p. 46, 89 | vendor |
| Gas valve check | Contrôle vannes gaz | operating phase 7 (`GasValveCheck`) | WTC p. 89 (p. 46 prints a longer form) | vendor |
| Post purge | Post-ventilation | operating phase 8 (`PostPurge`) | the word is the vendor's (WTC p. 46, 89); the manual prints a two-step phrase, the short form was accepted by the owner | owner |
| Forced venting | Ventilation forcée | operating phase 9 (`ForcedVenting`) | WTC-OB manual 83314005 p. 45 ("Ventilation forcée", phase 9 of the oil boiler; found 2026-11-27); the WTC-GB lists 0 to 8 | owner (2026-11-20, « je préfère Ventilation forcée », against a neutral "Phase 9"): the wording, not the meaning |
| Fault | Défaut | fault kind 0 (`fault`) | WTC p. 87 | vendor |
| Warning | Alarme | fault kind 1 (`warning`) | WTC p. 86 | vendor |
| Off | Arrêt | on / off 0 (`off`) | KA p. 103; FS p. 47 | vendor |
| On | Marche | on / off 1 (`on`) | KA p. 103; FS p. 47 | vendor |
| Priority | Priorité | hot-water loading priority 0 (`Priority`) | FS p. 59; KA p. 99 | vendor |
| Sliding | Mobile | hot-water loading priority 1 (`Sliding`) | FS p. 59 | vendor |
| Parallel | Parallèle | hot-water loading priority 2 (`Parallel`) | FS p. 59 (the display abbreviates) | vendor |
| Enabled | Activé | switch time 0 (`Enabled`) | no vendor word: the display shows dashes for an unused time (KA p. 107) | owner |
| Disabled | Désactivé | switch time 1 (`Disabled`) | same | owner |
| Monday | Lundi | weekday 1 (`Monday`) | KA p. 101, 106 | vendor |
| Tuesday | Mardi | weekday 2 (`Tuesday`) | KA p. 101, 106 | vendor |
| Wednesday | Mercredi | weekday 3 (`Wednesday`) | KA p. 106, 107 | vendor |
| Thursday | Jeudi | weekday 4 (`Thursday`) | glossary row "Monday … Sunday" | vendor |
| Friday | Vendredi | weekday 5 (`Friday`) | KA p. 101; FS p. 39 | vendor |
| Saturday | Samedi | weekday 6 (`Saturday`) | glossary row "Monday … Sunday" | vendor |
| Sunday | Dimanche | weekday 7 (`Sunday`) | KA p. 101, 106 | vendor |
| January | Janvier | month 1 (`January`) | calendar word; the manuals print no month name in full (KA p. 105) | owner |
| February | Février | month 2 (`February`) | same | owner |
| March | Mars | month 3 (`March`) | same | owner |
| April | Avril | month 4 (`April`) | same | owner |
| May | Mai | month 5 (`May`) | same | owner |
| June | Juin | month 6 (`June`) | same | owner |
| July | Juillet | month 7 (`July`) | same | owner |
| August | Août | month 8 (`August`) | same | owner |
| September | Septembre | month 9 (`September`) | same | owner |
| October | Octobre | month 10 (`October`) | same | owner |
| November | Novembre | month 11 (`November`) | same | owner |
| December | Décembre | month 12 (`December`) | same | owner |
| Standby | Standby | operating mode 1 (`Standby`) | gateway manual 83272304 p. 46 (the French edition keeps the English word) | vendor |
| Heating | Fonctionnement chauffage | operating mode 3 (`HeatingOperation`) | 83272304 p. 46 | vendor |
| Setback | Fonctionnement réduit | operating mode 4 (`SetbackOperation`) | 83272304 p. 46 | vendor |
| Holiday / summer | Vacances / Été | operating mode 5 (`HolidaySummer`) | 83272304 p. 46 ("Vacances / Eté") | vendor |
| Heating program 1, 2, 3 | Programme de chauffage 1, 2, 3 | operating mode 11, 12, 13 (`HeatingProgram1`–`3`) | 83272304 p. 46 | vendor |

22 `vendor`, 16 `owner`, none `provisional`. Added on 2026-11-27 with `OperatingMode`
([operating-mode.md](operating-mode.md)): the eighth list, operating mode, 7 entries, all
`vendor` (the gateway manual's words); proposed to the owner with the definition and
accepted as written on 2026-11-28. The forms chosen where the vendor prints two: the
short "Contrôle vannes gaz" for phase 7, phases 2 and 4 as printed, "Marche" / "Arrêt" for
on and off, the months and every label with a capital. The label of `ForcedVenting` was
`provisional` until 2026-11-20, when the owner chose to keep "Ventilation forcée" rather than a
neutral "Phase 9" (« je préfère Ventilation forcée »). That accepted the wording only. Since
2026-11-27 the label is the vendor's own term for phase 9 of the oil boiler WTC-OB (83314005
p. 45); on the WTC-GB of this installation the value is not expected (finding below). "Marche" / "Arrêt" suit
the bits that are outputs; an interface should word the bits that are facts (flame, fault,
service) itself rather than through this label.

## Labels of the fault codes (lot 3)

Proposed to the owner on 2026-11-28 with lot 3 of the vendor codes
([vendor-codes.md](vendor-codes.md), "Codes of lot 3 (fault codes)") and accepted as written the
same day; in the metadata the two lists carry `status = "accepted"`. The labels
are our own short wording of the manual's cause column; the French keeps the manual's terms
where it has one ("sonde", "pressostat", "multibloc gaz", "bouteille casse-pression" on the
WCM side, "bouteille de découplage" on the boiler side, "commande à distance", "module
d'extension", "manager de cascade"). Pages: WTC = 83251704 edition 1/2025-01 (warnings
pp. 84–85, faults pp. 86–87); KA = 83258404 p. 119; FS = 83277504 pp. 106–108. A number
printed in a range (181 … 188, 191 … 199) takes the range's label.

Choices to check: "Flamme parasite" (F23) is the manual's term, the English says what it is;
"Écart" for the two temperature differences (W/F15, W/F18); the boiler's "tableau de commande"
for the control panel (W/F57); "Pas de communication avec …" for every communication code, where
the manuals say "Problème de communication" (boiler) and "Défaut de communication" (WCM).

| Codes | English | French | Source | Status |
|---|---|---|---|---|
| F11 | Safety limiter above 105 °C | Limiteur de sécurité au-dessus de 105 °C | WTC p. 84–87 (1/2025-01) | accepted |
| W12 | Limiter, flow or return above 95 °C | Limiteur, départ ou retour au-dessus de 95 °C | WTC p. 84–87 (1/2025-01) | accepted |
| W14 | Limiter temperature rising too fast | Température du limiteur en hausse trop rapide | WTC p. 84–87 (1/2025-01) | accepted |
| W15, F15 | Flow/return difference too large | Écart départ/retour trop élevé | WTC p. 84–87 (1/2025-01) | accepted |
| W16 | Flue gas temperature too high | Température des fumées trop élevée | WTC p. 84–87 (1/2025-01) | accepted |
| W18, F18 | Limiter/flow difference too large | Écart limiteur/départ trop élevé | WTC p. 84–87 (1/2025-01) | accepted |
| W21, F21 | No flame at burner start | Pas de flamme au démarrage du brûleur | WTC p. 84–87 (1/2025-01) | accepted |
| W22 | Flame lost in operation | Perte de flamme en fonctionnement | WTC p. 84–87 (1/2025-01) | accepted |
| F23 | Flame signal without a flame | Flamme parasite | WTC p. 84–87 (1/2025-01) | accepted |
| W24 | Input H2 closed, burner lockout | Entrée H2 fermée, verrouillage du brûleur | WTC p. 84–87 (1/2025-01) | accepted |
| F30 | Safety limiter sensor fault | Défaut de la sonde du limiteur de sécurité | WTC p. 84–87 (1/2025-01) | accepted |
| F31 | Flue gas sensor fault | Défaut de la sonde fumées | WTC p. 84–87 (1/2025-01) | accepted |
| F32 | Air pressure switch not at rest | Pressostat d'air pas en position de repos | WTC p. 84–87 (1/2025-01) | accepted |
| W33 | Outside sensor fault | Défaut de la sonde extérieure | WTC p. 84–87 (1/2025-01) | accepted |
| W34 | Hot-water sensor fault | Défaut de la sonde ECS | WTC p. 84–87 (1/2025-01) | accepted |
| F35 | Flow sensor fault | Défaut de la sonde de départ | WTC p. 84–87 (1/2025-01) | accepted |
| F36 | System water pressure too low | Pression de l'installation trop faible | WTC p. 84–87 (1/2025-01) | accepted |
| F37 | Return sensor fault | Défaut de la sonde de retour | WTC p. 84–87 (1/2025-01) | accepted |
| F38 | Flue gas pressure switch does not switch at fan check | Pressostat fumées sans commutation au contrôle du ventilateur | WTC p. 84–87 (1/2025-01) | accepted |
| W39 | Hydraulic separator sensor fault | Défaut de la sonde de bouteille de découplage | WTC p. 84–87 (1/2025-01) | accepted |
| F41 | Gas valve leaking | Multibloc gaz non étanche | WTC p. 84–87 (1/2025-01) | accepted |
| F43 | Fan speed not reached | Vitesse du ventilateur non atteinte | WTC p. 84–87 (1/2025-01) | accepted |
| F44 | Fan rest position faulty | Position de repos du ventilateur défectueuse | WTC p. 84–87 (1/2025-01) | accepted |
| F45 | Air pressure switch does not switch on | Pressostat d'air ne s'enclenche pas | WTC p. 84–87 (1/2025-01) | accepted |
| F46 | Flue gas side pressure too high | Pression trop élevée côté fumées | WTC p. 84–87 (1/2025-01) | accepted |
| W47 | Gas pressure too low | Pression gaz trop faible | WTC p. 84–87 (1/2025-01) | accepted |
| W48, F48 | Flue gas damper run time exceeded | Durée d'enclenchement du clapet de fumées dépassée | WTC p. 84–87 (1/2025-01) | accepted |
| F49 | Input H2 closed, condensate lifting unit | Entrée H2 fermée, relevage des condensats | WTC p. 84–87 (1/2025-01) | accepted |
| F51 | Boiler data error | Erreur de données de la chaudière | WTC p. 84–87 (1/2025-01) | accepted |
| F52 | Burner data error | Erreur de données du brûleur | WTC p. 84–87 (1/2025-01) | accepted |
| F53 | Supply voltage out of tolerance | Alimentation électrique hors tolérances | WTC p. 84–87 (1/2025-01) | accepted |
| F54 | Electronic fault | Défaut électronique | WTC p. 84–87 (1/2025-01) | accepted |
| F55 | Reset too often | Déverrouillages trop fréquents | WTC p. 84–87 (1/2025-01) | accepted |
| W57, F57 | Automat/control panel communication | Communication automate/tableau de commande | WTC p. 84–87 (1/2025-01) | accepted |
| W80 | No communication with the system manager | Pas de communication avec le manager de cascade | WTC p. 84–87 (1/2025-01) | accepted |
| W81 | No communication with the room unit | Pas de communication avec la commande à distance | WTC p. 84–87 (1/2025-01) | accepted |
| W82 | No communication with module EM#2 | Pas de communication avec le module EM#2 | WTC p. 84–87 (1/2025-01) | accepted |
| W83 | No communication with module EM#3 | Pas de communication avec le module EM#3 | WTC p. 84–87 (1/2025-01) | accepted |
| W84 | No communication with module EM#4 | Pas de communication avec le module EM#4 | WTC p. 84–87 (1/2025-01) | accepted |
| W85 | No communication with module EM#5 | Pas de communication avec le module EM#5 | WTC p. 84–87 (1/2025-01) | accepted |
| W86 | No communication with module EM#6 | Pas de communication avec le module EM#6 | WTC p. 84–87 (1/2025-01) | accepted |
| W87 | No communication with module EM#7 | Pas de communication avec le module EM#7 | WTC p. 84–87 (1/2025-01) | accepted |
| W88 | No communication with module EM#8 | Pas de communication avec le module EM#8 | WTC p. 84–87 (1/2025-01) | accepted |
| W89 | Remote setpoint (input N1) failed | Consigne à distance (entrée N1) défaillante | WTC p. 84–87 (1/2025-01) | accepted |
| 130 | Flow sensor fault | Défaut de la sonde de départ | KA p. 119, FS pp. 106–108 | accepted |
| 131 | Plate exchanger primary sensor fault | Défaut de la sonde primaire de l'échangeur à plaques | KA p. 119, FS pp. 106–108 | accepted |
| 132 | Hydraulic separator sensor fault | Défaut de la sonde de bouteille casse-pression | KA p. 119, FS pp. 106–108 | accepted |
| 133 | Outside sensor fault | Défaut de la sonde extérieure | KA p. 119, FS pp. 106–108 | accepted |
| 134 | Hot-water sensor fault | Défaut de la sonde ECS | KA p. 119, FS pp. 106–108 | accepted |
| 135 | Hot-water circulation sensor fault | Défaut de la sonde de circulation ECS | KA p. 119, FS pp. 106–108 | accepted |
| 136 | External room sensor fault | Défaut de la sonde d'ambiance externe | KA p. 119, FS pp. 106–108 | accepted |
| 137 | Internal room sensor fault | Défaut de la sonde d'ambiance interne | KA p. 119, FS pp. 106–108 | accepted |
| 138 | Buffer sensor top fault | Défaut de la sonde haute du tampon | KA p. 119, FS pp. 106–108 | accepted |
| 139 | Buffer sensor bottom fault | Défaut de la sonde basse du tampon | KA p. 119, FS pp. 106–108 | accepted |
| 142 | PWM pump fault | Défaut de la pompe PWM | KA p. 119, FS pp. 106–108 | accepted |
| 149 | Condensate lifting unit safety switch (input H1) | Sécurité du relevage des condensats (entrée H1) | KA p. 119, FS pp. 106–108 | accepted |
| 154 | Internal EEPROM fault | Défaut interne EEPROM | KA p. 119, FS pp. 106–108 | accepted |
| 180 | No communication with the system manager | Pas de communication avec le manager de cascade | KA p. 119, FS pp. 106–108 | accepted |
| 181 | No communication with a room unit | Pas de communication avec une commande à distance | KA p. 119, FS pp. 106–108 | accepted |
| 182 | No communication with a room unit | Pas de communication avec une commande à distance | KA p. 119, FS pp. 106–108 | accepted |
| 183 | No communication with a room unit | Pas de communication avec une commande à distance | KA p. 119, FS pp. 106–108 | accepted |
| 184 | No communication with a room unit | Pas de communication avec une commande à distance | KA p. 119, FS pp. 106–108 | accepted |
| 185 | No communication with a room unit | Pas de communication avec une commande à distance | KA p. 119, FS pp. 106–108 | accepted |
| 186 | No communication with a room unit | Pas de communication avec une commande à distance | KA p. 119, FS pp. 106–108 | accepted |
| 187 | No communication with a room unit | Pas de communication avec une commande à distance | KA p. 119, FS pp. 106–108 | accepted |
| 188 | No communication with a room unit | Pas de communication avec une commande à distance | KA p. 119, FS pp. 106–108 | accepted |
| 189 | Input N1 fault | Défaut de l'entrée N1 | KA p. 119, FS pp. 106–108 | accepted |
| 190 | No communication with a heating module | Pas de communication avec un module d'extension | KA p. 119, FS pp. 106–108 | accepted |
| 191 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 192 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 193 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 194 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 195 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 196 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 197 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 198 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 199 | No communication with a boiler automat | Pas de communication avec un automate de chaudière | KA p. 119, FS pp. 106–108 | accepted |
| 200 | Bus address already taken | Adresse eBUS déjà occupée | KA p. 119, FS pp. 106–108 | accepted |
| 201 | Device address inside the cascade system | Adresse de l'appareil dans le système de cascade | KA p. 119, FS pp. 106–108 | accepted |
| 202 | Room unit address assigned to a hot-water loading circuit | Adresse de commande à distance affectée à un circuit de charge ECS | KA p. 119, FS pp. 106–108 | accepted |

## Findings: English wording of the lots and of the vendor

Where the lots word a thing differently from the vendor's English manuals. Nothing was changed
in the lots; the French follows the vendor's French in each case.

| The lots write | The vendor's English manual writes | Where |
|---|---|---|
| flow (temperature, setpoint) | "supply" in FS-en throughout; WTC-en uses "flow" and "supply" for the same value | FS-en p. 26, 35, 53; WTC-en p. 35, 39 |
| outside (temperature, sensor) | "external" | FS-en p. 13, 23; WTC-en p. 39 |
| weighted over time | "average external temperature"; "dampened" | WTC-en p. 39 (i 12); FS-en p. 34 |
| steepness of the heating curve | "Gradient"; the curve is the "heating reference line" | FS-en p. 30, 79; FSU-en p. 31 |
| hot water, domestic hot water | "DHW" | FS-en, WTC-en throughout |
| operating mode | "Type of operation" | FS-en p. 26; WTC-en p. 39 (i 20) |
| burner load | "Rating" for the value i 11; "load" for the limits P 36 to P 38 | WTC-en p. 39, 42 |
| set speed of the PWM pump | "Setpoint speed pump" (also "Pump rating" for the same i 22) | WTC-en p. 39, 74 |
| hot water exceed temperature | "DHW boost"; "Temperature increase during DHW operation" | FS-en p. 83 (P603); WTC-en p. 43 (P 50) |
| boiler boost offset | "Boil-MC-boost", boiler mixer circuit boost | FS-en p. 56 (P424) |
| lead time of the optimised switch-on | "switch on optimisation", "pre-set time" | FS-en p. 76 (P503) |
| switching differential | "switch diff", "switch differential"; "Switching differential DHW" in the boiler manual | FS-en p. 82; WTC-en p. 43 |
| fault (log, code) on the system manager | "Error history", "Error code", "error source" | FS-en p. 49 |
| fault, warning on the boiler | "Faults" (F), "Warnings" (W), "Fault history": same as the lots | WTC-en p. 73, 74 |
| firmware version | "Software version" | FS-en p. 48; WTC-en p. 40 |
| hydraulic separator | "de-couple", "hydraulic de-couple" | FS-en p. 62; WTC-en p. 48 |
| room unit, heating module, system manager | "remote control station", "extension module", "cascade manager" | FS-en p. 7; FSU-en p. 11 |
| summer / winter changeover | "Summer/Winter change-over" | FSU-en p. 33 |

Findings on content, for the owner:

- **`BlockingTime`** (`15.w.ka`, "minimum burner blocking time") is parameter 537 of the
  system manager by range (0 to 30 min). KA p. 86 describes 537 as the time during which a
  further boiler of the cascade is not switched on, not as a blocking time of the burner; the
  burner's own anti-cycling time is parameter P 34 of the boiler (WTC p. 49, 1 to 15 min).
  **Corrected on 2026-11-17 on the owner's word**: the comment now reads "blocking time
  before a further boiler of the cascade is switched on" (lot A, `66b775e`). From the manual,
  not from a test.
- **`BurnerServiceHours`** ("maintenance counter i45"): in both editions of the boiler manual
  the time since the last service is info value i 46, in tens of hours, and i 45 is the
  software version of the control panel (WTC p. 47, WTC-en p. 40). Neither says the counter
  counts burner hours. The comment may carry a wrong code; the manuals are of 2011 and 2020,
  the automat software on the installation may number differently, but the vendor service
  tool on it shows I45 as the version of the control panel and I46 as the burner operation
  since the last service (`service-tool-log.md`). **Corrected on 2026-11-17 on the owner's
  word**: the comment says i46 (lot E, `3e9347f`).
- **`CalorifierSwitchDiff`**: no parameter of KA prints 1 to 20 K. "Calorifier" appears in
  the vendor's English only as an info value (FSU-en p. 11) and once in WTC-en (p. 25), where
  the French edition says "stock tampon". The French uses that word, accepted by the owner on
  2026-11-20 (« ok »), supported by the "Tampon" menu of the KA manual (83258404 p. 92–93,
  P561 "Surch Accu" and P562 "Diff Accu"). Which parameter the register is stays a lead from
  one source: P562, the buffer switching differential, 1.0 to 7.0 K, factory 2.0 K, where the
  register reads 2.0.
- **`ChangeOverTime`** and **`DeCoupleMinTemp`**: the ranges of the lot (0 to 250 h, 0 to
  50 °C) are not those the manual prints for 532 (1 to 400 h) and 552 (8 to 78 °C). From 3.2.1
  `DeCoupleMinTemp` takes the manual's (`decouple-min-range`).
- **Sensor B22**: KA names B22 as the lot does (separator, or exchanger secondary side), with
  one page (p. 62) that swaps B22 and B24. The boiler and room-unit manuals know the
  separator sensor as B11, on the boiler.
- **Fault log entry**: the display numbers the entries from 01, the most recent (KA p. 110);
  the lot's `ErrorId` counts from 0. Not a contradiction, the register is an index.
- **Operating phases**: the value-list entries of the lots are the vendor's English phase
  names (WTC-en p. 39). Value lists are not translated in the CSV; their labels are in the
  section "Labels of the value-list entries".
- **`ForcedVenting` (operating phase 9) is carried without a source.** The phase list of the
  Info menu stops at 8 in both editions (WTC p. 46 and 89, WTC-en p. 39), no record under
  `evidence/` shows the value 9 on the bus, and the origin of the name is not recorded; the
  phases seen on the bus are 0 and 6. The entry is kept (a list entry that is never received
  decodes nothing wrongly, and removing it would retype the field), with this line as its
  record: not established. Its label's wording was accepted by the owner on 2026-11-20; its
  meaning was not. *Source found 2026-11-27:* phase 9 is forced ventilation on the
  oil boiler WTC-OB (83314005 p. 45) and post-purge on the WTC 15-A … 32-A (83053005 p. 41); the
  WTC-GB edition 1/2025-01 still stops at 8 (p. 44)
  ([broadcast-kastatus.md](broadcast-kastatus.md), "Phase list: sources").
- **Hot-water loading priority (was `DHWOperationMode`).** The glossary row "hot water
  operating mode" (WTC p. 42, KA p. 32: the hot-water mode of the user level) had been
  applied to register `23 00` of the system manager, which is the parameter "DHW operation"
  / "Service ECS" of the chapter on the priority of the hot-water loading (FS p. 59, FS-en
  p. 55). Corrected on the owner's decision of 2026-11-18: the message is
  `DHWLoadingPriority`, the row is replaced by the two rows on the loading priority, and no
  comment uses "hot water operating mode" any more. Of its three values only 0 was read;
  1 and 2 are not established ([ka-reads.md](ka-reads.md), note of 2026-11-18).

## Not verified

- No term was checked on the display of a device. The French display of the WCM-FS 2.0 time
  programs (weekday list, name of a switching period) is in a manual not at hand; "plage
  horaire" is the wording of the system-manager manual and of the older room unit.
- The manuals were read as text extracted from the PDF files; a term printed only inside a
  picture of a display may have been missed, and page numbers were not checked against paper.
- The pairing of a comment with a vendor term rests on the meaning of the comment, and for
  eight settings on the ranges above; it was not checked by changing a setting.
- The French manuals vary: "hors-gel" and "antigel", "programme de chauffe" and "programme de
  chauffage", "bouteille casse-pression" (KA, FS) and "bouteille de découplage" (WTC),
  "légionelle" and "légionnelle". One form was chosen per term.

## Equipment and date

Manuals of the device types of the test installation: two WTC-GB condensing boilers in
cascade, system manager WCM-KA, room units WCM-FS and heating modules WCM-EM. 2026-11-17;
labels of the value-list entries and loading priority, 2026-11-18 (FS p. 59 and FS-en p. 55
read again that day).

## Labels of the holiday year registers

On 2026-11-29 the owner agreed (in the session, « Oui, corrige ») to relabel the two registers
`HolidayStartThird` and `HolidayEndThird`, once their meaning was established as the year on two
digits (`on-site-displays-2026-11-29.md`, section 8): "Holiday start year" / « Année de début des
vacances », "Holiday end year" / « Année de fin des vacances ». They replace "…, third register" /
« …, troisième registre ». The message names keep `Third` (names are frozen). The write conditions
no longer carry `open = ["meaning"]`.

For definitions 3.0.0 (owner's decision to rename them in the next major version; prepared
2026-12-15 on the local `next-300`) the messages are named `HolidayStartYear` and
`HolidayEndYear`, and the field `third` of the grouped reads `year`. The labels above do not
change.

## Labels and comments of the room-unit clock (2026-12-01)

The five labels and the five comments were accepted by the owner on 2026-12-01 (ticked below). The five clock registers of the room units (`SystemDay`,
`SystemMonth`, `SystemYear`, `SystemHour`, `SystemMinute` on `fs1`, `fs2`, `fs3`;
[raw-probe-2026-12-01.md](raw-probe-2026-12-01.md)). No manual was read for a vendor term of the
clock of the room unit; "jour du mois", "mois", "année", "heure", "minute" are the accepted
terms of the system manager's clock, "commande à distance" the glossary term for the room unit.
"Clock" / « Horloge » is the new word: the room-unit entries sit in the menu "Heating circuit
info", where a bare "Hour" would not say which hour. Tick a line when the owner has accepted it.

| | English | French proposal | Used for |
|---|---|---|---|
| ☑ | Clock, day of the month | Horloge, jour du mois | label of `SystemDay` |
| ☑ | Clock, month | Horloge, mois | label of `SystemMonth` |
| ☑ | Clock, year | Horloge, année | label of `SystemYear` |
| ☑ | Clock, hour | Horloge, heure | label of `SystemHour` |
| ☑ | Clock, minute | Horloge, minute | label of `SystemMinute` |
| ☑ | clock of the room unit, day of the month | horloge de la commande à distance, jour du mois | comment of `SystemDay` |
| ☑ | clock of the room unit, month | horloge de la commande à distance, mois | comment of `SystemMonth` |
| ☑ | clock of the room unit, year on two digits | horloge de la commande à distance, année sur deux chiffres | comment of `SystemYear` |
| ☑ | clock of the room unit, hour | horloge de la commande à distance, heure | comment of `SystemHour` |
| ☑ | clock of the room unit, minute | horloge de la commande à distance, minute | comment of `SystemMinute` |

Alternative for the labels: the manager's own ("Day of the month" / « Jour du mois », "Month",
"Year", "Hour", "Minute"), already accepted, without "Clock".

## Comment of the check byte of the boilers' parameter block (2026-12-01)

Accepted by the owner on 2026-12-01 (ticked below): the comment of `InstallerParameters5` on `bc1` and `bc2`
says that the byte at EEPROM `0x51` is the check byte of the block
([bc-parameter-block-check-byte.md](bc-parameter-block-check-byte.md)). No manual names this
byte. "octet de contrôle" is ordinary computing vocabulary for a check byte; "bloc" and
"non décodé" likewise; "niveau chauffagiste" and "cascade" are terms already accepted.

| | English | French proposal | Used for |
|---|---|---|---|
| ☑ | heating-specialist parameters: address of the boiler in the cascade; the byte at EEPROM 0x51 (seventh data byte, not decoded) is the check byte of the block 0x1b to 0x50 | paramètres du niveau chauffagiste : adresse de la chaudière dans la cascade ; l'octet en EEPROM 0x51 (septième octet de données, non décodé) est l'octet de contrôle du bloc 0x1b à 0x50 | comment of `InstallerParameters5` |

Alternative for "octet de contrôle": « somme de contrôle », the word the French glossary would
use for a checksum; the rule is not a sum, hence the proposal.

## Value labels of the control variation (2026-12-01)

Accepted by the owner on 2026-12-01 (ticked below): the four entries of the value list of `ControlVariation`
([service-tool-control-variation-decouple-max.md](service-tool-control-variation-decouple-max.md)).
The French terms are those of the room-unit display and manual (83277504, p. 36: "Const. Dép",
"Extérieur", "Ambiance", "Exté./Amb."), written out.

| | ebusd name | English label | French label |
|---|---|---|---|
| ☑ | `ConstantFlow` | Constant flow temperature | Départ constant |
| ☑ | `Outside` | Outside temperature | Extérieur |
| ☑ | `OutsideAndRoom` | Outside and room temperature | Extérieur et ambiance |
| ☑ | `Room` | Room temperature | Ambiance |

In 2.5.0 (compatible, the field stays a number) the comment of `ControlVariation` names the
four values with these labels, written in lower case: "control variation of the heating
circuit (parameter 315): 0 constant flow temperature, 1 outside temperature, 2 outside and room
temperature, 3 room temperature" / « variante de régulation du circuit de chauffage (paramètre
315) : 0 départ constant, 1 extérieur, 2 extérieur et ambiance, 3 ambiance ». The German and
Dutch comments take the settings of the table in FS-de and FS-nl, p. 48 (rows above, German and
Dutch terms).

## Comments and labels of the two status bits that follow the demand (2026-12-01)

The two comments and the two labels were accepted by the owner on 2026-12-01 (ticked below;
[boiler-status-demand-bits.md](boiler-status-demand-bits.md)). The comments are on `weishaupt`
since `bdec4cd`, the labels since `f8d9a57`, where they replace "Burner" / « Brûleur » and
"Fan" / « Ventilateur ».
"manager de cascade" and "post-ventilation" are terms already accepted; "demande de puissance"
is new here, next to the accepted "demande de chaleur" of `PowerDemand`: the bits follow the
power request of that telegram (its status byte), not the temperature it asks for.

| | English | French proposal | Used for |
|---|---|---|---|
| ☑ | follows the power request of the cascade manager, not the burner: on from the request to its end, also with the burner off (the name is historical) | suit la demande de puissance du manager de cascade, pas le brûleur : actif de la demande à sa fin, même brûleur arrêté (le nom est historique) | comment of `burnerstatus` |
| ☑ | follows the power request of the cascade manager, not the fan: on before the burner starts, off in post-purge (the name is historical) | suit la demande de puissance du manager de cascade, pas le ventilateur : actif avant le démarrage du brûleur, inactif en post-ventilation (le nom est historique) | comment of `fan` |
| ☑ | Power request taken | Demande de puissance prise en compte | label of `burnerstatus`, in place of "Burner" / « Brûleur » |
| ☑ | Power requested | Puissance demandée | label of `fan`, in place of "Fan" / « Ventilateur » |

Alternative not taken for the labels, since what tells the two bits apart is not established: one
neutral pair, "Power request (1)" / « Demande de puissance (1) » and "Power request (2)" /
« Demande de puissance (2) ». Or keep the present labels until a next major version renames
the fields.

## Value labels of the oil automat's operating phases (2026-12-14)

Accepted by the owner on 2026-12-14 as proposed (« J'accepte les sept libellés de phase »; ticked
below; first written with `provisional = true` in `[values]` of the sidecar): the new entries of the WTC-OB phase list `_oilOperatingPhase` of `08.w.ob.HW5103`
([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md), section "Operating phase of the oil
automat"). The French labels are the manual's terms (83314005, 1/2024-06, p. 45, info value i10);
the English ones translate them. Phases 0, 1, 8 and 9 reuse `BurnerOff`, `StandbyCheckFan`,
`PostPurge` and `ForcedVenting` and their accepted labels: the manual's terms for 1, 8 and 9 are
those labels (1 « Ventilateur à l'arrêt » against the accepted « Contrôle du ventilateur à
l'arrêt », the same check), and 0 is the idle state of both lists. Value lists carry no German
or Dutch label (the sidecar has English and French only).

| | ebusd name | Phase | English label | French label | Source |
|---|---|---|---|---|---|
| ☑ | `OilPreheating` | 2 | Oil preheating | Préchauffage fioul | 83314005 p. 45 |
| ☑ | `PrepurgePreignition` | 3 | Prepurge / pre-ignition | Préventilation / Préallumage | 83314005 p. 45 |
| ☑ | `SafetyTime` | 4 | Safety time | Temps de sécurité | 83314005 p. 45 |
| ☑ | `PostIgnition` | 5 | Post-ignition | Post-allumage | 83314005 p. 45 |
| ☑ | `FlameStabilisation` | 6 | Flame stabilisation | Stabilisation de flamme | 83314005 p. 45 |
| ☑ | `ControlRelease` | 7 | Control release | Libération du régulateur | 83314005 p. 45 |
| ☑ | `Cutoff` | 12 | Cutoff | Coupure | not in the manual: seen during one W12 cutoff, third-party |

## WTC-OB registers, status broadcast and two label changes (2026-12-15)

Proposed and accepted by the owner on 2026-12-15 (« Labels: all accepted »; ticked below). The
labels of the nine registers and the two label changes are in 2.5.0 (`weishaupt`, commits
"WTC-OB info values, pump, fault code and P31" and "WTC-OB labels of phase 7 and flame losses");
those of `Status`, of its fields and its three comment strings travel with that message, which
waits for 3.0.0 (local branch `next-300`, commit "status broadcast of the WTC-OB"). Record: [wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md),
section of 2026-12-15. French terms from the WTC-OB manual 83314005 (1/2024-06) where it prints
one.

### Labels of the new messages (`08.w.ob`)

| | Message | English label | French label | Source of the French term |
|---|---|---|---|---|
| ☑ | `Load` | Burner load (i11) | Puissance du brûleur (i11) | accepted label of `KaStatus.load`; manual p. 45 « Puissance » |
| ☑ | `OutsideWeightedTemp` | Weighted outside temperature (i12) | Température extérieure pondérée (i12) | 83314005 p. 45 |
| ☑ | `HeatDemandTemp` | Flow setpoint (i13) | Consigne de température départ (i13) | 83314005 p. 45 |
| ☑ | `FlueGasTemp` | Flue gas temperature (i31) | Température des fumées (i31) | 83314005 p. 46; label of `bc1` |
| ☑ | `OutsideTemp` | Outside temperature (i33) | Température extérieure (i33) | 83314005 p. 46; label of `bc1` |
| ☑ | `DHWTemp` | Hot-water temperature (i34) | Température ECS (i34) | 83314005 p. 46 |
| ☑ | `PumpStatus` | Pump (register 466) | Circulateur (registre 466) | owner proposal: which pump is not known |
| ☑ | `ErrorStatus` | Fault code | Code défaut | accepted label of `ka/ErrorStatus` |
| ☑ | `SupplyMaxTemp` | Maximum flow temperature (P31) | Température de départ maximale (P31) | accepted field label of the WTC-GB P31 |
| ☑ | `Status` (3.0.0 draft) | Boiler status | État de la chaudière | accepted label of `KaStatus` |

Menus: the i-values 11 to 13, the pump, the fault code and the status go to `info`, the sensors to
`info_sensors`, P31 to `specialist`; no new menu.

### Field labels of `Status` (`fields.ob_status`, 3.0.0 draft)

Reused from `KaStatus` as accepted: status byte, operating phase, flame, burner load, flue gas,
hot water, outside and weighted outside temperature. New:

| | Field | English label | French label | Source of the French term |
|---|---|---|---|---|
| ☑ | `solenoidvalve1` / `2` | Oil solenoid valve 1 / 2 | Électrovanne 1 / 2 | 83314005 p. 45, i21 |
| ☑ | `cutoff` | Cutoff (W12) | Coupure (W12) | accepted value label `Cutoff` |
| ☑ | `heatingrelease` | Heating release (H1) | Libération chauffage (H1) | 83314005 p. 48, P16 |
| ☑ | `diverterheating` | Diverter valve on heating | Vanne 3 voies sur chauffage | 83314005 p. 45, i20 |
| ☑ | `diverterdhw` | Diverter valve on hot water | Vanne 3 voies sur ECS | 83314005 p. 45, i20 |
| ☑ | `supplytemp` | Flow temperature | Température de départ | 83314005 p. 46, i30 |
| ☑ | `supplysettemp` | Flow setpoint | Consigne de température départ | 83314005 p. 45, i13 |

### New comment strings (`src/fr.yaml`, `de.yaml`, `nl.yaml`)

| | English | French | German (provisional) | Dutch (provisional) |
|---|---|---|---|---|
| ☑ | outside temperature, weighted over time (info value i12) | température extérieure pondérée (valeur d'information i12) | gedämpfte Außentemperatur (Anlagenwert i12) | gedempte buitentemperatuur (installatiewaarde i12) |
| ☑ | flow setpoint (info value i13) | consigne de température départ (valeur d'information i13) | Vorlaufsolltemperatur (Anlagenwert i13) | gewenste vertrektemperatuur (installatiewaarde i13) |
| ☑ | pump, 0 off and 1 on (register 466); which pump is not established | circulateur, 0 arrêt et 1 marche (registre 466) ; quel circulateur n'est pas établi | Pumpe, 0 aus und 1 ein (Register 466); welche Pumpe, ist nicht festgestellt | pomp, 0 uit en 1 aan (register 466); welke pomp is niet vastgesteld |
| ☑ | status the oil boiler broadcasts every 30 s | état que la chaudière fioul diffuse toutes les 30 s | Status, den der Ölkessel alle 30 s sendet | status die de stookolieketel elke 30 s uitzendt |
| ☑ | set during the cutoff of a warning W12 (phase 12), seen once | actif pendant la coupure d'une alarme W12 (phase 12), vu une fois | gesetzt während der Abschaltung einer Warnung W12 (Phase 12), einmal gesehen | gezet tijdens de uitschakeling bij een waarschuwing W12 (fase 12), één keer gezien |
| ☑ | heating release from input H1 | libération chauffage par l'entrée H1 | Heizungsfreigabe über den Eingang H1 | vrijgave verwarming via ingang H1 |

The three strings of `Status` add six provisional terms, to enter the German and Dutch tables
above when `Status` lands with 3.0.0 (left out of them so that the counts of the 2.5.0 notice
hold): Heizungsfreigabe über den Eingang H1 / vrijgave verwarming via ingang H1, Abschaltung /
uitschakeling (a W12 cutoff), Ölkessel / stookolieketel (no German WTC-OB manual at hand; not
checked in the Dutch one).

The other comments of the new messages reuse accepted strings. The Dutch terms have not been
read by a Dutch speaker; "gedempte buitentemperatuur" and "gewenste vertrektemperatuur" are the
ones `nl.yaml` already uses.

### Two label changes (applied 2026-12-15)

| | What | Now | Proposed English | Proposed French | Source |
|---|---|---|---|---|---|
| ☑ | value `ControlRelease` (phase 7 of the oil list) | Control release / Libération du régulateur | Control release (burner in operation) | Libération du régulateur (brûleur en service) | 83314005 p. 45 prints « Libération du régulateur » only; the reporter reads the phase as "burner in operation", and « Brûleur en service » is the accepted label of the gas phase 6 |
| ☑ | field `flamelosses` of `ob/OperatingStatistics1` | Flame losses (by the symbol) / Pertes de flamme (selon le symbole) | Flame losses | Disparitions de flamme | 83314005 p. 46, i48 « Comptage disparitions de flammes »; the doubt (i48 or the W22 counter) stays in the comment, where "by the firmware symbol" is kept |

The ebusd name `ControlRelease` is not changed (a value name is frozen until 3.0.0). The sidecar
has English and French labels only, so there is no Dutch label to change; the Dutch comment
"teller vlamuitval, volgens het firmwaresymbool" stays with the English comment.

**Effect on entity ids.** `ha-weishaupt` (1.7.0, `entity.py`) names an entity from the label
(`has_entity_name`, translation from the metadata) and keys it by `unique_id` = entry and
circuit / message / field, never setting `entity_id`. Home Assistant derives the entity id from
the name once, when it first registers the entity, and keeps it afterwards. So the label change
renames the friendly name on existing installations and leaves their entity ids as they are
(`sensor.…_flame_losses_by_the_symbol` stays); a new installation gets `…_flame_losses`. No
published entity id changes on an installation that has it; two installations of the same
version may differ. The companion ships its own `translations/en.json` built from the
metadata, so a changed label reaches Home Assistant only with a companion release. The value
label of phase 7 changes a state text only, no id. Applied in 2.5.0 after the owner's
acceptance. The two WTC-GB labels with "(by the symbol)"
(`eventcounters.burnerhourstoday`, `ignitionstoday`) are out of this proposal: no vendor term
replaces them.

## Status broadcast of the system manager, `ka/Status` (2026-12-15)

Accepted by the owner on 2026-12-15 for definitions 3.0.0, as proposed (approach « Nouveau
ka/Status », « J'accepte les quatre »; ticked below;
[kastatus-manager-fields.md](kastatus-manager-fields.md)). Under a system manager the broadcast
`f1 fe 50 0a` is decoded as `ka/Status` (15.w.ka); `KaStatus` keeps its names for a boiler
without a manager. Four fields take the manager's meaning; the others keep the names and labels
of `KaStatus`. "Bouteille casse-pression" and "demande de chaleur" are terms already accepted
(`ka/DeCoupleTemp`, `ka/HeatDemandTemp`); "charge ECS" is the term of the hot-water settings.

| | Former field (`KaStatus`) | Field of `ka/Status` | English label | French label |
|---|---|---|---|---|
| ☑ | `flame` | `boilerdemand` | Power requested from the boilers | Puissance demandée aux chaudières |
| ☑ | `dhwpump` | `dhwload` | Hot-water load | Charge ECS |
| ☑ | `supplytemp` | `decoupletemp` | De-couple temperature (B22) | Température de bouteille casse-pression (B22) |
| ☑ | `supplysettemp` | `heatdemandtemp` | Heat demand | Demande de chaleur |

The message label "System manager status" / « État du manager de cascade » follows the
accepted approach; it was not put to the owner word by word.

## Comment of the WTC-OB pump register (2.5.1, proposed 2026-12-15)

The owner of the WTC-OB stated on `aghulas/weishaupt-ebus#2` (2026-12-15, 18:39 UTC) that
register 466 is the boiler's only pump, on in heating and in hot-water charging through the
diverter valve, off without demand ([record](wtc-ob-third-party-reads.md), section "Raw answers
of the nine registers"). The comment of `PumpStatus` (`08.w.ob.HW5103`) loses "which pump is not
established" and says so. Comment only: name, type, register and metadata label ("Pump
(register 466)" / « Circulateur (registre 466) ») do not change; the metadata description is the
comment. Accepted by the owner on 2026-12-15 (☑), applied on `weishaupt` for 2.5.1.

| | English | French | German | Dutch |
|---|---|---|---|---|
| ☑ | pump, 0 off and 1 on (register 466): the boiler's only pump, on in heating and while hot water is loaded (through the diverter valve), off without demand | circulateur, 0 arrêt et 1 marche (registre 466) : seul circulateur de la chaudière, en marche en chauffage et pendant la charge ECS (par la vanne d'inversion), à l'arrêt sans demande | Pumpe, 0 aus und 1 ein (Register 466): einzige Pumpe des Kessels, ein im Heizbetrieb und während der Warmwasser-Ladung (über das Umschaltventil), aus ohne Anforderung | pomp, 0 uit en 1 aan (register 466): enige pomp van de ketel, aan bij verwarming en tijdens de warmwaterlading (via het drie-weg-ventiel), uit zonder vraag |

Terms reused from accepted strings: « charge ECS » (P52, « durée maximale de charge ECS »),
« vanne d'inversion » / Umschaltventil / drie-weg-ventiel (i20 of the WTC-OB), Warmwasser-Ladung
and warmwaterlading (P52). "aus ohne Anforderung" and "uit zonder vraag" are new wording, not
read by a German or Dutch speaker. The row of 2026-12-15 above ("which pump is not established")
is replaced by this one once the owner accepts it.

## Boiler status bits, `powerrequested` and `powerrequesttaken` (3.0.0, 2026-12-15)

After the read of the fan speed against the bits over one start and one stop of boiler 2
([record](boiler-status-demand-bits.md), section of 2026-12-15 "one start and one stop"), the
owner accepted on 2026-12-15 (« PowerRequested / PowerRequestTaken ») the two names for the
shared boiler status (`Boiler1Status`, `Boiler2Status`, `KaStatus`), with `renamed_from` and the
labels accepted on 2026-12-01 unchanged, and (« Mêmes noms que la chaudière ») the same names for
`ka/Status`, with a known limit: never seen set under a manager.

| | Bit | Before (2.x) | From 3.0.0 | English label | French label |
|---|---|---|---|---|---|
| ☑ | `20` | `fan` | `powerrequested` | Power requested | Puissance demandée |
| ☑ | `02` | `burnerstatus` | `powerrequesttaken` | Power request taken | Demande de puissance prise en compte |

The comments of the fields are new wording, not put to the owner word by word ("on while the
boiler has a power request of the cascade manager, from the request to its end, whatever the
burner does"; for `ka/Status` "same bit as in the boiler status; never seen set in the manager's
broadcast"); German and Dutch not read by a speaker.

## Input and output bits of the WTC-GB, `bc1` / `bc2` `Inputs` and `Outputs` (3.2.1 draft, accepted 2026-12-17)

New messages of `08.w.bc1.SW1104` / `18.w.bc2.SW1104` (shared include `wtc_inc.tsp`), read only
([automat-statistics-inventory.md](automat-statistics-inventory.md), sections 5 and 6), proposed
and accepted by the owner on 2026-12-17 (« Oui, accepte les libellés »). Only bits the capture of 2026-12-17 settles are named; the
`ukn…` fields keep a neutral name and are not shown (`skip`), the pair called "heat request" in
section 5 included (section 6: bit 4 follows MFA1). MFA1 is the boiler manual's name of the
multi-function output (P13, "variabler Ausgang" in German, as `FunctionMFA1` of the oil file).
German and Dutch `provisional`, as all German and Dutch strings.

| | Where | English | French | German | Dutch |
|---|---|---|---|---|---|
| ☑ | entry `bc1/Inputs`, `bc2/Inputs` | Inputs | Entrées | Eingänge | Ingangen |
| ☑ | entry `bc1/Outputs`, `bc2/Outputs` | Outputs | Sorties | Ausgänge | Uitgangen |
| ☑ | field `airpressureswitch` | Air pressure switch | Pressostat d'air | Luftdruckwächter | Luchtdrukschakelaar |
| ☑ | field `flame` (distinct from `Status.flame`, same device) | Flame input | Entrée flamme | Eingang Flamme | Ingang vlam |
| ☑ | fields `gasvalvesbit0`, `2`, `3` | Gas valves, bit 0 (2, 3) | Vannes gaz, bit 0 (2, 3) | Gasventile, Bit 0 (2, 3) | Gasventielen, bit 0 (2, 3) |
| ☑ | field `ignition` | Ignition | Allumage | Zündung | Ontsteking |
| ☑ | field `mfa1` | Output MFA1 | Sortie MFA1 | Ausgang MFA1 | Uitgang MFA1 |

Field names in the CSV (identifiers, for the owner too): `Inputs`: `ukn0`, `airpressureswitch`,
`ukn2`, `ukn3`, `ukn4`, `ukn5`, `flame`, `ukn7` (bits 0 to 7); `Outputs`: `gasvalvesbit0`,
`ignition`, `gasvalvesbit2`, `gasvalvesbit3`, `mfa1`, `ukn5`, `ukn6`, `ukn7`.

Comment strings, new in 3.2.1 (translation files of the fork):

| | English | French | German | Dutch |
|---|---|---|---|---|
| ☑ | input bits: air pressure switch, flame | bits d'entrée : pressostat d'air, flamme | Eingangsbits: Luftdruckwächter, Flamme | ingangsbits: luchtdrukschakelaar, vlam |
| ☑ | output bits: gas valves, ignition, MFA1 | bits de sortie : vannes gaz, allumage, MFA1 | Ausgangsbits: Gasventile, Zündung, MFA1 | uitgangsbits: gasventielen, ontsteking, MFA1 |
| ☑ | never seen to change, set on a running and on an idle burner | jamais vu changer, à 1 brûleur en marche comme à l'arrêt | nie verändert gesehen, gesetzt bei laufendem wie bei stehendem Brenner | nooit zien veranderen, gezet bij draaiende en bij stilstaande brander |
| ☑ | air pressure switch: closed while the fan runs at pre-purge or post-purge speed, open at the low firing speed and at rest | pressostat d'air : fermé quand le ventilateur tourne à la vitesse de pré-ventilation ou de post-ventilation, ouvert à la vitesse basse en fonctionnement et à l'arrêt | Luftdruckwächter: geschlossen, solange das Gebläse mit Vor- oder Nachspüldrehzahl läuft, offen bei niedriger Betriebsdrehzahl und im Stillstand | luchtdrukschakelaar: gesloten zolang de ventilator op voor- of naspoeltoerental draait, open bij laag branderbedrijfstoerental en in rust |
| ☑ | set from the start of a burner cycle to the end of its post-purge, one reading after MFA1 at the start, with it at the stop | à 1 du début d'un cycle du brûleur à la fin de sa post-ventilation, une lecture après MFA1 au début, avec elle à l'arrêt | gesetzt vom Beginn eines Brennerzyklus bis zum Ende seiner Nachspülung, beim Start eine Lesung nach MFA1, beim Abschalten mit ihm | gezet van het begin van een branderperiode tot het einde van het naspoelen, bij de start één uitlezing na MFA1, bij het uitschakelen samen ermee |
| ☑ | set at rest, clear during a burner cycle; bits 4 and 5 were both clear for one reading at each change | à 1 à l'arrêt, à 0 pendant un cycle du brûleur ; les bits 4 et 5 étaient tous deux à 0 pendant une lecture à chaque changement | gesetzt im Stillstand, gelöscht während eines Brennerzyklus; die Bits 4 und 5 waren bei jedem Wechsel eine Lesung lang beide gelöscht | gezet in rust, gewist tijdens een branderperiode; bits 4 en 5 waren bij elke wissel één uitlezing lang beide gewist |
| ☑ | flame: on from the ignition to the first step of the stop | flamme : active de l'allumage à la première étape de l'arrêt | Flamme: ein von der Zündung bis zum ersten Schritt der Abschaltung | vlam: aan van de ontsteking tot de eerste stap van het uitschakelen |
| ☑ | clear around the start and the stop of a burner cycle, toggling in the pre-purge; set while firing and at rest | à 0 autour du démarrage et de l'arrêt d'un cycle du brûleur, basculant pendant la pré-ventilation ; à 1 en fonctionnement et à l'arrêt | gelöscht um Start und Abschaltung eines Brennerzyklus, wechselnd während der Vorspülung; gesetzt im Betrieb und im Stillstand | gewist rond de start en het uitschakelen van een branderperiode, wisselend tijdens het voorspoelen; gezet in bedrijf en in rust |
| ☑ | gas valve group, bit 0: on from the ignition to the first step of the stop, with bits 2 and 3 | groupe des vannes gaz, bit 0 : actif de l'allumage à la première étape de l'arrêt, avec les bits 2 et 3 | Gruppe der Gasventile, Bit 0: ein von der Zündung bis zum ersten Schritt der Abschaltung, mit den Bits 2 und 3 | groep van de gasventielen, bit 0: aan van de ontsteking tot de eerste stap van het uitschakelen, met bits 2 en 3 |
| ☑ | ignition: on for a few seconds at the start of the flame | allumage : actif quelques secondes à l'apparition de la flamme | Zündung: einige Sekunden ein, wenn die Flamme entsteht | ontsteking: enkele seconden aan bij het ontstaan van de vlam |
| ☑ | gas valve group, bit 2: on from the ignition to the first step of the stop, with bits 0 and 3 | groupe des vannes gaz, bit 2 : actif de l'allumage à la première étape de l'arrêt, avec les bits 0 et 3 | Gruppe der Gasventile, Bit 2: ein von der Zündung bis zum ersten Schritt der Abschaltung, mit den Bits 0 und 3 | groep van de gasventielen, bit 2: aan van de ontsteking tot de eerste stap van het uitschakelen, met bits 0 en 3 |
| ☑ | gas valve group, bit 3: on from the ignition to the first step of the stop, with bits 0 and 2 | groupe des vannes gaz, bit 3 : actif de l'allumage à la première étape de l'arrêt, avec les bits 0 et 2 | Gruppe der Gasventile, Bit 3: ein von der Zündung bis zum ersten Schritt der Abschaltung, mit den Bits 0 und 2 | groep van de gasventielen, bit 3: aan van de ontsteking tot de eerste stap van het uitschakelen, met bits 0 en 2 |
| ☑ | multi-function output MFA1: on from the start of a burner cycle to the end of its post-purge | sortie multifonction MFA1 : active du début d'un cycle du brûleur à la fin de sa post-ventilation | variabler Ausgang MFA1: ein vom Beginn eines Brennerzyklus bis zum Ende seiner Nachspülung | variabele uitgang MFA1: aan van het begin van een branderperiode tot het einde van het naspoelen |
| ☑ | on from the start of a burner cycle to about a minute after its post-purge, with bit 6 | actif du début d'un cycle du brûleur jusqu'à environ une minute après sa post-ventilation, avec le bit 6 | ein vom Beginn eines Brennerzyklus bis etwa eine Minute nach seiner Nachspülung, mit Bit 6 | aan van het begin van een branderperiode tot ongeveer een minuut na het naspoelen, met bit 6 |
| ☑ | on from the start of a burner cycle to about a minute after its post-purge, with bit 5 | actif du début d'un cycle du brûleur jusqu'à environ une minute après sa post-ventilation, avec le bit 5 | ein vom Beginn eines Brennerzyklus bis etwa eine Minute nach seiner Nachspülung, mit Bit 5 | aan van het begin van een branderperiode tot ongeveer een minuut na het naspoelen, met bit 5 |
| ☑ | on while the boiler is in standby and through every burner cycle, off in deep idle | actif quand la chaudière est en attente et pendant chaque cycle du brûleur, inactif en repos profond | ein, solange der Kessel in Bereitschaft ist und während jedes Brennerzyklus, aus in tiefer Ruhe | aan zolang de ketel stand-by staat en tijdens elke branderperiode, uit in diepe rust |

## Oil boiler i22, `ob/PumpLoad` (3.1.2, accepted 2026-12-16)

Name and labels of `PumpLoad` of `08.w.ob.HW5103` ([wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md),
section "i22 and `0xfdba`"), proposed and accepted by the owner on 2026-12-16 (« Oui, accepte-les »). They follow the pump
rating parameters of the same file (P42 to P45, "Heating pump rating …", `PumpLoad…` fields).
German and Dutch `provisional`, as all German and Dutch strings.

| | Where | English | French | German | Dutch | Source |
|---|---|---|---|---|---|---|
| ☑ | entry `ob/PumpLoad` and its field `value` | Heating pump rating (i22) | Puissance circulateur chauffage (i22) | Pumpenleistung Heizbetrieb (i22) | Pompvermogen verwarming (i22) | as P42 / P43 of the same file |

Comment string, new in 3.1.2 (translation files of the fork):

| | English | French | German | Dutch |
|---|---|---|---|---|
| ☑ | heating pump rating set value (info value i22), XRAM 0xe245: 0 with the pump off, the rating of parameter P44 just after the pump started with the burner off | consigne de puissance du circulateur de chauffage (valeur d'information i22), XRAM 0xe245 : 0 circulateur arrêté, la puissance du paramètre P44 juste après le démarrage du circulateur, brûleur arrêté | Sollwert der Leistung der Heizungspumpe (Anlagenwert i22), XRAM 0xe245: 0 bei ausgeschalteter Pumpe, … | gewenst vermogen van de verwarmingspomp (installatiewaarde i22), XRAM 0xe245: 0 met de pomp uit, … |

## WTC-OB pressures renamed for Home Assistant discovery (3.2.0, accepted 2026-12-16)

Identifiers of `08.w.ob.HW5103` renamed so that stock ebusd discovery announces them as
pressures ([ha-discovery-pressure-names.md](ha-discovery-pressure-names.md)); renaming even if it
breaks existing installations was the owner's decision of 2026-12-16. Only the names change:
labels and comment strings stay as accepted for 3.1.1, so no translation key changes. Both names
accepted by the owner on 2026-12-16 (« accepte les noms et regroupe en 3.2.0 »); the labels repeat
the accepted ones for reference.

| | Where | Before | From 3.2.0 | English label (unchanged) | French label (unchanged) | Why this name |
|---|---|---|---|---|---|---|
| ☑ | field of `ob/SensorValues` | `systempressure` | `waterpressure` | System pressure (i19) | Pression de l'installation (i19) | no "temp" in message + field; the ebusd name of a heating water pressure (`WaterPressure` of the Vaillant files) |
| ☑ | message of `ob` | `SystemPressureMin` | `WaterPressureMin` | Minimum system pressure (P39) | Pression minimale de l'installation (P39) | the same, for the warning threshold of that pressure |

German (Anlagendruck, Minimaler Anlagendruck) and Dutch (Installatiedruk, Minimale
installatiedruk) labels also stay. Not chosen: `SystemPressure` with any suffix (the "temp" is in
"systempressure" itself), `PlantPressure` / `InstallationPressure` (no ebusd precedent).

## Oil boiler XRAM block, `ob/SensorValues` (3.1.1, accepted 2026-12-16)

Name and labels of `SensorValues` of `08.w.ob.HW5103` ([wtc-ob-xram-reads.md](wtc-ob-xram-reads.md),
[wtc-ob-third-party-reads.md](wtc-ob-third-party-reads.md), section "XRAM block"), proposed and
accepted by the owner on 2026-12-16 (« Garde les libellés et le nom SensorValues »), after the
owner chose distinct labels for the three values that registers of the same circuit also give
(« Distinct labels »). German and Dutch were accepted without the reading of a German- or
Dutch-speaking reader: they stay `provisional` in the sense of this file.

| | Where | English | French | German | Dutch | Source |
|---|---|---|---|---|---|---|
| ☑ | entry `ob/SensorValues` | Temperatures and pressures (i30, i31, i36, i37, i19, i16) | Températures et pressions (i30, i31, i36, i37, i19, i16) | Temperaturen und Drücke (i30, i31, i36, i37, i19, i16) | Temperaturen en drukken (i30, i31, i36, i37, i19, i16) | proposed |
| ☑ | field `systempressure` | System pressure (i19) | Pression de l'installation (i19) | Anlagendruck (i19) | Installatiedruk (i19) | as `SystemPressureMin` (P39) |
| ☑ | field `supplytemp` | Flow temperature, whole degrees (i30) | Température de départ, degrés entiers (i30) | Vorlauftemperatur, ganze Grad (i30) | Vertrektemperatuur, hele graden (i30) | proposed |
| ☑ | field `fluegastemp` | Flue gas temperature, whole degrees (i31) | Température des fumées, degrés entiers (i31) | Abgastemperatur, ganze Grad (i31) | Rookgastemperatuur, hele graden (i31) | proposed |
| ☑ | field `returntemp` | Return temperature, whole degrees (i36) | Température retour, degrés entiers (i36) | Rücklauftemperatur, ganze Grad (i36) | Teruglooptemperatuur, hele graden (i36) | proposed |

`combustionairtemp` (i37) and `combustionchamberpressure` (i16) take the accepted labels of the
fault history. Comment strings, new in 3.1.1 (translation files of the fork):

| | English | French | German | Dutch |
|---|---|---|---|---|
| ☑ | info values i30, i31, i36, i37, i19 and i16, XRAM 0xe316 to 0xe31c | valeurs d'information … XRAM 0xe316 à 0xe31c | Anlagenwerte … XRAM 0xe316 bis 0xe31c | installatiewaarden … XRAM 0xe316 tot 0xe31c |
| ☑ | system pressure (info value i19); moves by 0.1 to 0.2 bar with the pump on or off, so a step of that size is no leak | pression de l'installation (valeur d'information i19) ; varie de 0,1 à 0,2 bar selon que le circulateur tourne ou non … | Anlagendruck (Anlagenwert i19); ändert sich um 0,1 bis 0,2 bar … | installatiedruk (installatiewaarde i19); verandert 0,1 tot 0,2 bar … |

## Boiler status byte 6, `storagetemp` (3.1.0, 2026-12-16)

After the record [boiler-status-byte6.md](boiler-status-byte6.md) (byte 6 is not the flue gas,
and fits half degrees), the owner chose on 2026-12-16 the name `StorageTemp` and the label
"Storage tank temperature", neutral (a tank, not specifically a buffer or hot water), for every
model of the status telegram, without `renamed_from`.

| | Byte | Before (up to 3.0.2) | From 3.1.0 | English | French | German | Dutch |
|---|---|---|---|---|---|---|---|
| ☑ | 6 | `fluegastemp`, whole degrees | `storagetemp`, half degrees | Storage tank temperature | Température du réservoir de stockage | Speichertemperatur | Temperatuur opslagvat |

Labels in the four languages and the comment of the field accepted by the owner on 2026-12-16
(« Oui, accepte-les »). German and Dutch were accepted without the reading of a German- or
Dutch-speaking reader: they stay `provisional` in the German and Dutch sense of this file. No
vendor term for a neutral storage tank was found (the WTC-A manual says « stock tampon », the
buffer).

## Gas boilers of the WTC-A series and other 3.1.0 strings (accepted 2026-12-16)

Labels and comment strings of definitions 3.1.0, proposed and accepted by the owner on
2026-12-16 (« Oui, accepte-les »), all rows of both tables: the files
`08.w.ga12.SW1200` and `08.w.ga315.SW0315` (third-party data,
[wtc45a-third-party-data.md](wtc45a-third-party-data.md),
[wtc25a-sw0315-third-party-reads.md](wtc25a-sw0315-third-party-reads.md)) and the corrected
description of `PowerRequestTaken`. Where a term is the manual's, the source is the WTC 15-A to
32-A manual 83053005 (French edition; no English, German or Dutch edition at hand, so those
columns are `provisional`). German and Dutch were accepted by the owner without the reading of a
German- or Dutch-speaking reader, so they stay `provisional` in the sense of this file.

| | Where | English | French | German | Dutch | Source |
|---|---|---|---|---|---|---|
| ☑ | device `gas-boiler-a` (type `gas_boiler_a`) | Gas boiler WTC-A | Chaudière gaz WTC-A | Gas-Brennwertkessel WTC-A | Gascondensatieketel WTC-A | proposed |
| ☑ | menu `gas_boiler_a.info` | Info | Info | Info | Info | manual p. 41 (Info mode) |
| ☑ | menu `gas_boiler_a.specialist` | Heating specialist parameters | Paramètres chauffagiste | Parameter der Fachmann-Ebene | Parameters van het vakmanmenu | manual pp. 42–44 |
| ☑ | phase 7, value `GasValve1Check` | Gas valve V1 check | Contrôle de la vanne gaz V1 | Prüfung Gasventil V1 | Controle gasventiel V1 | manual p. 41 |
| ☑ | phase 8, value `GasValve2Check` | Gas valve V2 check | Contrôle de la vanne gaz V2 | Prüfung Gasventil V2 | Controle gasventiel V2 | manual p. 41 |
| ☑ | entry `ga12`/`ga315` `Status` | Boiler status | État de la chaudière | Kesselstatus | Ketelstatus | labels of `KaStatus` |
| ☑ | field `burnerrunning` | Burner in operation (heating) | Brûleur en fonctionnement (chauffage) | Brenner in Betrieb (Heizung) | Brander in werking (verwarming) | proposed |
| ☑ | field `storagetemp` of `ga_status` | Storage tank temperature | Température du réservoir de stockage | Speichertemperatur | Temperatuur opslagvat | as in the other status messages (above) |
| ☑ | entry `InstallerParameters` (`ga12`, `ga315`) | Flow limits and pump | Limites de départ et circulateur | Vorlaufgrenzen und Pumpe | Vertrekgrenzen en pomp | proposed |
| ☑ | field `supplymaxtemp` | Maximum flow temperature (P31) | Température de départ maximale (P31) | Maximale Vorlauftemperatur (P31) | Maximale vertrektemperatuur (P31) | parameter list, manual pp. 42–44 |
| ☑ | field `supplyswitchdiff` | Flow switching difference (P32) | Différentiel de départ (P32) | Schaltdifferenz Vorlauftemperatur (P32) | Schakeldifferentieel vertrektemperatuur (P32) | parameter list, manual pp. 42–44 |
| ☑ | field `pumprunonheating` | Pump run-on, heating (P41) | Post-fonctionnement circulateur, chauffage (P41) | Pumpennachlaufzeit Heizbetrieb (P41) | Pompnalooptijd verwarming (P41) | parameter list, manual pp. 42–44 |
| ☑ | field `pumploadmin` | Minimum pump speed (P42) | Vitesse mini pompe (P42) | Minimale Pumpendrehzahl (P42) | Minimaal pomptoerental (P42) | manual p. 43 (« vitesse mini pompe ») |
| ☑ | field `pumploadmax` | Maximum pump speed (P43) | Vitesse maxi pompe (P43) | Maximale Pumpendrehzahl (P43) | Maximaal pomptoerental (P43) | manual p. 43 (« vitesse maxi pompe ») |
| ☑ | entry `ga315/SupplyMinTemp` | Minimum flow temperature (P30) | Température de départ minimale (P30) | Minimale Vorlauftemperatur (P30) | Minimale vertrektemperatuur (P30) | parameter list, manual pp. 42–44 |
| ☑ | entry `ga315/OutsideTempCorrection` | Outside sensor correction (P20) | Correction de la sonde extérieure (P20) | Außenfühler-Korrektur (P20) | Buitenvoeler-correctie (P20) | parameter list, manual pp. 42–44 |

Comment strings (translation files of the fork), new in 3.1.0 and not read by the owner:

| | English | French | German | Dutch |
|---|---|---|---|---|
| ☑ | status the gas boiler broadcasts every 30 s | état que la chaudière gaz diffuse toutes les 30 s | Status, den der Gaskessel alle 30 s sendet | status die de gasketel elke 30 s uitzendt |
| ☑ | on while the burner is in operation for heating (phase 6) | actif pendant que le brûleur fonctionne pour le chauffage (phase 6) | an, solange der Brenner für die Heizung in Betrieb ist (Phase 6) | aan zolang de brander voor verwarming in werking is (fase 6) |
| ☑ | heating-specialist parameters … | paramètres du niveau chauffagiste … | Parameter der Fachmann-Ebene … | parameters van het vakmanmenu … |
| ☑ | minimum / maximum pump rating (parameter P42 / P43) | vitesse minimale / maximale du circulateur | minimale / maximale Pumpendrehzahl | minimaal / maximaal pomptoerental |
| ☑ | (`PowerRequestTaken`, added) on a single boiler without manager what it follows is not established | sur une chaudière seule sans manager, ce qu'il suit n'est pas établi | bei einem einzelnen Kessel ohne Manager ist nicht ermittelt, was es anzeigt | bij een alleenstaande ketel zonder manager is niet vastgesteld wat het volgt |
| ☑ | (`SystemWeekday`) clock of the room unit, day of the week | horloge de la commande à distance, jour de la semaine | Uhr der Fernbedienstation, Wochentag | klok van de afstandsbedieningseenheid, weekdag |

The page references are those the metadata file cites; the manual was not re-read for this
table.

## German and Dutch labels of the metadata (3.0.1, proposed 2026-12-15)

Decided by the owner on 2026-12-15: the final 3.0.x gives every label of the metadata sidecar
(`metadata/weishaupt.toml`, branch `next-300`) a German and a Dutch text beside the English and
French, so that an interface can show the installation in German and Dutch. The owner reads
neither language: both are `proposed` in `[status.languages]` of the sidecar until a reader of
the language accepts them, apart from the accepted English and French.

**Method.** A label is the term of the vendor's manual in that language where one prints it,
shortened to a name as the English and French labels are, and otherwise the vocabulary the
German and Dutch descriptions already use (`src/de.yaml`, `src/nl.yaml`; glossary above and
"Dutch terms"). Per language a label is `vendor` when every term in it is printed in a manual
of that language (cited below or in the glossary), `provisional` otherwise. No passage is
copied: a fault or parameter label is the printed wording, shortened.

**Read on 2026-12-15**, in the public copies on the vendor's web site (the partner portal serves
the French editions only): OB-de (new, row above), OB-nl, WTC-de, WTC-nl, KA-de, KA-nl, FS-de,
FS-nl, FSU-de, FSU-nl, the same editions as in the table at the top. Printed page = PDF page in
all of them. The German and Dutch editions of the gateway manual (French 83272304, where the
French operating-mode labels come from) are not on the vendor's site (83272301 and 83272307 not
found); the operating modes are taken from KA and FSU instead.

| Labels | English | German | German source | Dutch | Dutch source |
|---|---|---|---|---|---|
| device | Oil boiler WTC-OB | Öl-Brennwertkessel WTC-OB | OB-de p. 1 | Stookoliecondensatieketel WTC-OB | OB-nl p. 1 |
| devices, schemes | system manager, room unit, heating module | Kaskadenmanager, Fernbedienstation, Erweiterungsmodul | KA-de p. 1, 111; FS-de p. 1, 45 | cascademanager, afstandsbedieningseenheid, uitbreidingsmodule | KA-nl p. 1, 113; FS-nl p. 1, 45 |
| boiler automat (scheme, codes 191–199) | WCM-CPU, WCM-CUI | Kesselelektronik, Kesselschaltfeld | WTC-de p. 82 (W57) | ketelelektronica, ketelschakelveld | WTC-nl p. 86 (W57) |
| menus, boiler | Info; Sensors; System info; Heating specialist parameters; Fault history | Info; Sensoren; Systeminfo; Parameter der Fachmann-Ebene; Fehlerspeicher | WTC-de p. 43–45, 80; OB-de p. 43, 100 | Info; Sensoren; Systeeminfo; Parameters van het vakmanmenu; Foutgeheugen | WTC-nl p. 41–43, 84; OB-nl p. 43, 100 |
| menus, system manager | Cascade; Hydraulic separator / exchanger; Buffer; Hot water; Date and time; Time programs; Fault log; Settings; Heating circuit 1 | Kaskade; Weiche / Plattenwärmetauscher (display "Weiche / PWT"); Puffer; Warmwasser; Zeit-Datum; Zeitprogramm; Fehlerhistorie; Einstellungen; Heizkreis 1 | KA-de p. 28, 36, 50, 62–64 | Cascade; Evenwichtsfles / platenwarmtewisselaar (display "Evenwichtsfles / PWT"); Buffervat; Warm water; Tijdstip-datum; Tijdprogramma; Foutenhistoriek; Instelling; Stookkring 1 | KA-nl p. 28, 36, 50, 62–64 |
| menus | Direct circuit | Direkter Pumpenheizkreis | FS-de p. 102 | Directe pompstookkring | FS-nl p. 102 |
| menus, room unit / module | Heating circuit info; Heating circuit; Control behaviour | Heizkreis Info; Heizkreis; Regelverhalten | FS-de p. 35–38 | Stookkring info; Stookkring; Regeling | FS-nl p. 35–38 |
| menu, installation | Date and time | Datum und Uhrzeit | KA-de p. 103 | Datum en tijdstip | KA-nl p. 105 |
| operating phases of the WTC-GB (i10, 0–8) | Burner off … Post purge | Brenner aus; Ruhestandskontrolle Gebläse; Vorbelüftungsdrehzahl erreichen; Vorbelüftung; Zünddrehzahl erreichen; Zündung; Brenner in Betrieb; Relaiskontrolle Gasventile; Nachbelüftung | WTC-de p. 44 (phase 8 printed with the speed step; shortened as in French) | Brander uit; Ruststandscontrole ventilator; Voorventilatietoerental bereiken; Voorventilatie; Ontstekingstoerental bereiken; Ontsteking; Brander in werking; Relaiscontrole gasventielen; Naventilatie | WTC-nl p. 42 (same shortening) |
| operating phases of the WTC-OB (i10, 1–9) | Oil preheating … Forced venting | Ölvorwärmung; Vorbelüftung / Vorzündung; Sicherheitszeit; Nachzündung; Flammenstabilisierung; Reglerfreigabe (Brenner in Betrieb); Zwangsbelüftung | OB-de p. 44 | Stookolievoorverwarming; Voorventilatie / voorontsteking; Veiligheidstijd; Naontsteking; Vlamstabilisatie; Regelvrijgave (brander in werking); Gedwongen verluchting | OB-nl p. 44 |
| hot-water priority, holiday level | Priority, Sliding, Parallel; Antifreeze, Setback | Vorrang, Gleitend, Parallel; Frost, Absenk | FS-de p. 56; KA-de p. 44, FSU-de p. 36 | Voorrang, Glijdend, Parallel; Vorst, Verlaagd (display "Verlag.") | FS-nl p. 56; KA-nl p. 44, FSU-nl p. 37 |
| heating circuit type | Floor base heating … Universal | Fußbodenerwärmung; Fußbodenheizung; Radiator 60 °C; Radiator 70 °C; Konvektor; Universal | FS-de p. 46; KA-de p. 52 (display "FBH-Erwärm", "Radiator60") | Vloeropwarming; Vloerverwarming; Radiator 60 °C; Radiator 70 °C; Convector; Universeel | FS-nl p. 46; KA-nl p. 52 |
| operating mode | Standby; Heating; Setback; Holiday / summer; Heating program 1–3 | Standby; Heizbetrieb; Absenkbetrieb; Urlaub / Sommer; Heizprogramm 1–3 | KA-de p. 33, 37; FSU-de p. 15 | Standby; Verwarming; Verlaagde werking; Vakantie / zomer; Stookprogramma 1–3 | KA-nl p. 33, 37; FSU-nl p. 16 |
| control variation (values) | Constant flow temperature … Room temperature | Konstante Vorlauftemperatur; Außentemperaturgeführt; Außentemperatur- und raumgeführt; Raumgeführt | FS-de p. 48 (glossary) | Constante vertrektemperatuur; Weersafhankelijk; Weersafhankelijk en ruimtegestuurd; Ruimtegestuurd | "Dutch terms", row control variation |
| parameters of the WTC-OB (P10–P78) | Configuration (P10) … Fan speed, stage 1 (P78) | as printed, e.g. Gerätekonfiguration, Bewertung Gebäude, Heizkurven-Steilheit, Brennertaktsperre, Optimierung Weichenregelung, Abzugswert Warmwasser im Absenkbetrieb, Zeit Nachbelüftung, Zündstromschwelle, eBUS-Speisung | OB-de p. 46–49 | as printed, e.g. Toestelconfiguratie, Gebouwtype, Stookcurves-steilheid, Uitstel van de branderstart, Optimalisatie regeling evenwichtsfles, Hysterese ontsteking, eBus-voeding | OB-nl p. 46–49 |
| info values of the WTC-OB | i10–i48 | Betriebsphase, Leistung, gemittelte Außentemperatur, Vorlaufsollwert, Brennerlaufzeit bis zur Störung, Feuerraumdruck, Dreiwegeventil, Magnetventil(e), Verbrennungslufttemperatur, Brennerstarts, Betriebsstunden Brenner, Zeit seit der letzten Wartung, Ölzähler, Flammenausfälle | OB-de p. 44, 45, 101 | Bedrijfsfase, Vermogen, Gemiddelde buitentemperatuur, Gewenste vertrekwaarde, Branderlooptijd tot storing, Vuurhaarddruk, Drie-weg-ventiel, Magneetventiel(en), Verbrandingsluchttemperatuur, Branderstarts, Werkingsuren brander, Tijd sinds het laatste onderhoud, Stookolieteller, Vlamuitval | OB-nl p. 44, 45, 101 |
| status bits of the WTC-OB | Flame; Oil solenoid valve 1, 2; Heating release (H1); Diverter valve on heating / hot water | Flamme; Magnetventil 1, 2; Heizkreis-Freigabe (H1); Dreiwegeventil auf Heizbetrieb / Warmwasser | OB-de p. 40, 44, 47 | Vlam; Magneetventiel 1, 2; Stookkring-vrijgave (H1); Drie-weg-ventiel op verwarmingsmodus / warm water | OB-nl p. 41, 44, 47 |
| parameters and info values of the WTC-GB | P12–P70, i11–i46 | the German descriptions' terms (glossary, "German terms without a row above") | WTC-de p. 44–48 | the Dutch descriptions' terms ("Dutch terms") | WTC-nl p. 42–46 |
| warnings and faults of the WTC-GB | F11 … W57, F54 | the fault texts of the descriptions of the fault counters, shortened; F54 Elektronikfehler | WTC-de p. 82–85 | same; F54 Elektronische fout | WTC-nl p. 86–89 |
| warnings W80–W89 of the WTC-GB | No communication with … | Kommunikation zu(r/m) … fehlerhaft; Temperaturfernsteuerung (Eingang N1) fehlerhaft | WTC-de p. 82, 83 | Probleem communicatie met …; Fout bij afstandssturing temperatuur (ingang N1) | WTC-nl p. 87 |
| WCM fault codes 130–202 | Flow sensor fault … Room unit address assigned to a hot-water loading circuit | the fault table's texts, shortened (sensor numbers left out): Vorlauffühler defekt, Weichenfühler defekt, Pufferfühler oben / unten defekt, PWM-Pumpe defekt, Interner Fehler EEPROM, Kommunikationsfehler zum Kaskadenmanager / zu einer Fernbedienstation / zu einem Erweiterungsmodul / zu einer Kesselelektronik, Fehler N1-Eingang, Buskennung belegt, Adresse W-Gerät im Kaskadensystem | KA-de p. 112; FS-de p. 103, 104 | same: Vertrekvoeler defect, Evenwichtsflesvoeler defect, Buffervatvoeler bovenaan / onderaan defect, PWM-pomp defect, Interne fout EEPROM, Communicatiefout naar …, Fout N1-ingang, Buskenning bezet, Adres W-toestel in cascadesysteem | KA-nl p. 114; FS-nl p. 103, 104 |
| status bit | Manual start-up | Handbetrieb | FS-de p. 28 | Handbedrijf | FS-nl p. 28 |
| clock, holiday, fault log | Day of the week; Summer time start / end; Fault code, Origin (of the entry) | Wochentag; Sommerzeit Start / Ende; Fehlercode, Fehlerquelle | KA-de p. 29, 63, 103 | Weekdag; Zomertijd start / einde; Foutcode, foutbron | KA-nl p. 29, 63, 105 |

Everything else in the German and Dutch labels is a term of the glossary rows above (German
columns, "German terms without a row above", "Dutch terms"), with their sources.

### Labels with no printed term (provisional)

German: 121 of the 473 label texts, Dutch: 128 (vendor: 352 and 345). The texts are counted
once each (`{n}`, `{day}` and `{slot}` patterns as one). Grouped:

| Group | German | Dutch | Why provisional |
|---|---|---|---|
| fault counters, history slots and entries, pointers | Fehlerzähler (Block n); Zähler des Fehlers n; Fehlerspeicher, Speicherplatz n / Eintrag n / neuester Eintrag / Schreibzeiger; Fehlernummer; Adresse des zuletzt geschriebenen Bytes | Foutentellers (blok n); Teller van fout n; Foutgeheugen, plaats n / vermelding n / meest recente vermelding / schrijfwijzer; Foutnummer; Adres van de laatst geschreven byte | memory layout of the automat, not a manual notion (as in the descriptions) |
| event counters and statistics | Ereigniszähler; Brennerstunden / Zündungen heute (nach dem Symbol); Netz-Einschaltungen; Resets; Abschaltungen; Stunden unter Netzspannung; Fehlzündungen; Zähler; Brennerbetrieb; Statistik; Prozesswerte | Gebeurtenistellers; Branderuren / Ontstekingen vandaag (volgens het symbool); Inschakelingen van de netspanning; Resets; Uitschakelingen; Uren onder netspanning; Mislukte ontstekingen; Tellers; Branderwerking; Statistiek; Proceswaarden | firmware counters and service-tool tabs, which no manual names |
| time-program slots | Warmwasser- / Zirkulationsprogramm, {day}, Zeitfenster {slot}; Beginn, Ende (aktiviert); Aktiviert, Deaktiviert | WW- / Circulatieprogramma, {day}, tijdvenster {slot}; Begin, Einde (ingeschakeld); Ingeschakeld, Uitgeschakeld | the manuals show times ("--:--"), not slots; the heating-program slots are vendor ("Heizphase", "verwarmingsfase") |
| settings stored in the room unit | … (gespeichert); in der Fernbedienstation gespeichert | … (opgeslagen); opgeslagen in de afstandsbedieningseenheid | "stored" is not a manual notion |
| clock, months, fault date | Uhr, …; Tag des Monats; Monat; Jahr; Stunde; Minute; Sekunde; Januar … Dezember | Klok, …; Dag van de maand; Maand; Jaar; Uur; Minuut; Seconde; januari … december | calendar words; no manual prints them in full |
| demand telegrams and status | Statusbyte; Anforderungsstatus; Modulationsanforderung; angeforderte Vorlauftemperatur (gesendet); Leistungsanforderung (übernommen); Leistung angefordert; Datenaustausch …; Konfigurationsstatus; Softwareversion, Haupt- / Nebenteil | Statusbyte; Aanvraagstatus; Modulatievraag; Gevraagde vertrektemperatuur (verzonden); Vermogensaanvraag (overgenomen); Vermogen aangevraagd; Gegevensuitwisseling …; Configuratiestatus; Softwareversie, hoofd- / subdeel | the telegrams are not described in any manual |
| manufacturer parameters A17–A43 of the WTC-OB | Herstellerparameter An | Fabrikantparameter An | read through the vendor service tool; the manuals print the heading "Spezielle Anlagenparameter" / "Speciale installatieparameters" (OB-de, OB-nl p. 64) for another list, so it was not used |
| single words | Anlage (device "Installation"); Warmwasserpumpe; Mischer zu / auf; Estrichtemperatur; aktuelle Raumsolltemperatur; Abschaltung (W12, phase 12); Fehlercodes der WCM-Regler; Urlaubsbeginn / Urlaubsende, Monat, Jahr | Installatie; Warmwaterpomp; Mengkraan dicht / open; Dekvloertemperatuur; Actuele gewenste ruimtetemperatuur; Uitschakeling; Foutcodes van de WCM-regelaars; Begin / einde vakantie, dag, maand, jaar | no printed term; phase 12 is not in any manual |
| Dutch only | — | Ketelstatus, Status ketel n, Status cascademanager; Foutcode / foutbron van de vermelding | "status" and "vermelding" have no Dutch source ("Dutch terms") |

### Choices a reviewer should check first

1. **The WTC-OB in German** (about 70 labels): OB-de had not been read before; its terms differ
   from the WTC-GB's for the same notion (Gerätekonfiguration, Heizkurven-Steilheit,
   gemittelte Außentemperatur against "gedämpfte" of the system manager, Abschalttemperatur
   Abgasweg for P33). The labels follow each device's own manual.
2. **The fault and warning labels** (the most visible text): shortened from the fault tables
   with the sensor numbers left out. Shared texts: 180 and W80 have one label, "Kommunikations-
   fehler zum Kaskadenmanager" / "Communicatiefout naar de cascademanager" (the WTC manuals
   print "Kommunikation zum Kaskadenmanager fehlerhaft" / "Probleem communicatie met
   cascademanager" for W80).
3. **Recurring provisional German terms**: "Speicherplatz", "Eintrag", "Zeitfenster",
   "gespeichert", "Fehlerzähler"; Dutch: "plaats", "vermelding", "tijdvenster", "opgeslagen".
4. **Debris in the Dutch manuals, not followed**: FS-nl p. 103 gives 181–188 as the WCM-CPU
   (the German says the room unit, as does KA-nl p. 114); KA-nl renders the cascade value
   "Zeitlich" as "Tijdelijk". Followed as printed but worth a look: "Buskenning bezet" (both
   Dutch manuals), "Hysterese ontsteking" for P63 where the German says "Zündstromschwelle".
5. **Dutch wording of the pending review** (`aghulas/ebusd-configuration#2`, 24 strings of
   `src/nl.yaml`): the labels follow the rows of "Dutch terms", which already read as that pull
   request (P10 "Toestelconfiguratie", P40, P41, P49, i48), while `src/nl.yaml` on the branch
   keeps the former wording until it is merged.
6. **Labels shortened against the manual's form**: phase 8 of the WTC-GB ("Nachbelüftung",
   "Naventilatie"; printed with the speed step, as for French); P38 of the WTC-OB "Betriebsweise
   Brenner" (printed "Betriebsweise" under the burner heading).

## Two comments of the boiler status on the WTC-A series (3.0.2, accepted 2026-12-16)

Comments of the fields `OperatingPhase` and `CircPump` of `Status` (`KaStatus`, `ka/Boiler1Status`,
`ka/Boiler2Status`), fork `next-300` `e3ee4bb`; evidence [broadcast-kastatus.md](broadcast-kastatus.md) (phase list of the
WTC 15-A to 32-A, manual 83053005 p. 41) and [wtc45a-third-party-data.md](wtc45a-third-party-data.md)
(third party). No name or label changes. Status: accepted by the owner 2026-12-16, with the cautious
wording: the phase comment names the range of the manual (WTC 15-A to 32-A) only, as the 45-A
reading is third-party data; "exactly" dropped from the `CircPump` comment. German and Dutch
stay provisional, as all German and Dutch strings.

| English | French | German (provisional) | Dutch (provisional) |
|---|---|---|---|
| burner operating phase; on a WTC-A boiler (WTC 15-A to 32-A, vendor manual) 7 and 8 are the checks of gas valves V1 and V2 and 9 the post-purge | phase de fonctionnement du brûleur ; sur une chaudière de la série WTC-A (WTC 15-A à 32-A, notice du fabricant), 7 et 8 sont les contrôles des vannes gaz V1 et V2 et 9 la post-ventilation | Betriebsphase des Brenners; bei einem Kessel der Reihe WTC-A (WTC 15-A bis 32-A, Herstelleranleitung) sind 7 und 8 die Prüfungen der Gasventile V1 und V2 und 9 die Nachbelüftung | bedrijfsfase van de brander; bij een ketel van de reeks WTC-A (WTC 15-A tot 32-A, handleiding van de fabrikant) zijn 7 en 8 de controles van de gasventielen V1 en V2 en 9 de naventilatie |
| on a WTC-GB equal to Pump; on a single gas boiler WTC 25-A or 45-A on while the burner fires, not a circulation pump (seen on two other installations) | sur une WTC-GB, égal à Pump ; sur une chaudière gaz seule WTC 25-A ou 45-A, actif pendant que le brûleur fonctionne, pas une pompe de circulation (vu sur deux autres installations) | bei einem WTC-GB gleich Pump; bei einem einzelnen Gaskessel WTC 25-A oder 45-A ein, solange der Brenner in Betrieb ist, keine Zirkulationspumpe (auf zwei anderen Anlagen gesehen) | bij een WTC-GB gelijk aan Pump; bij een alleenstaande gasketel WTC 25-A of 45-A aan zolang de brander in werking is, geen circulatiepomp (gezien op twee andere installaties) |

Terms reused from the labels: "vannes gaz" / "Gasventile" / "gasventielen" (gas valve labels),
"post-ventilation" / "Nachbelüftung" / "naventilatie" (label of phase 8), "pompe de
circulation", "Zirkulationspumpe", "circulatiepomp" (the circulation pump). The WTC-A manual
was read in its 2005 edition (83053005); its German and Dutch terms for the two valve checks
were not looked up: "Prüfung" / "controle" are provisional. `Pump` is the field name, left as is.

## Reduced operation and building construction (accepted 2026-12-18)

Labels of two read-only room-unit messages, fork branch `fs-296-306`; evidence
[room-unit-reduced-operation-construction.md](room-unit-reduced-operation-construction.md). Status: accepted by the owner
2026-12-18 as proposed. The French terms of the room-unit manual's installer menu (83277504 p. 38,
parameters 501 and 504) were not looked up: the French labels follow the service tool's
English captions and the accepted `Antifreeze` / `Setback` labels. German and Dutch stay
provisional, as all German and Dutch strings.

| | Item | English | French | German (provisional) | Dutch (provisional) |
|---|---|---|---|---|---|
| ☑ | `ReducedOperation` (P501, register 306) | Reduced operation | Fonctionnement en réduit | Absenkart | Verlaagde werking |
| ☑ | `BuildingConstruction` (P504, register 296) | Building construction | Type de construction | Bauweise | Bouwwijze |
| ☑ | value `Heavy` | Heavy | Lourde | Schwer | Zwaar |
| ☑ | value `Light` | Light | Légère | Leicht | Licht |

`ReducedOperation` uses the accepted labels of `Antifreeze` (Hors-gel) and `Setback` (Réduit).

## WTC 15-A automat 03.06, `08.w.ga306.SW0306` (4.0.0-rc.3, labels accepted 2026-12-21)

Record: [wtc15a-sw0306-third-party-reads.md](wtc15a-sw0306-third-party-reads.md). P31, P41, P51
and P52 take the labels accepted for the same parameters of `08.w.ga12` / `08.w.ga315` and
`08.w.ob`; nothing new there. The four new labels below were proposed on 2026-12-20 and
accepted by the owner on 2026-12-21. From 4.3.0 the fields for P20, P32, P34, P36, P37, P38, P50 and
P53 were added by the reporter with the labels already accepted for these parameters; one label is new,
proposed 2026-12-23, accepted by the owner on 2026-12-24: the entry `ga306/InstallerParameters7`, "Hot
water and outside sensor" / « ECS et sonde extérieure » / "Warmwasser und Außenfühler" / "Warm water en
buitenvoeler" / "CWU i czujnik zewnętrzny" / "ACS e sonda esterna", in place of the label of its single
field P52. The four labels of 2026-12-21:

| Where | en | fr | de | nl | pl | it |
|---|---|---|---|---|---|---|
| field `burnerstarts` (`fields.ga306_counters`) | Burner starts since reset (I40) | Démarrages brûleur depuis la remise à zéro (I40) | Brennerstarts seit Rücksetzung (I40) | Branderstarts sinds reset (I40) | Starty palnika od resetu (I40) | Avviamenti bruciatore dall'azzeramento (I40) |
| field `burnerhours` (`fields.ga306_counters`) | Burner hours since reset (I41) | Heures brûleur depuis la remise à zéro (I41) | Brennerstunden seit Rücksetzung (I41) | Branderuren sinds reset (I41) | Godziny pracy palnika od resetu (I41) | Ore bruciatore dall'azzeramento (I41) |
| entry `ga306/InstallerParameters6` | Flow limit, pump run-on and hot water | Limite de départ, post-fonctionnement circulateur et ECS | Vorlaufgrenze, Pumpennachlauf und Warmwasser | Vertrekgrens, pompnaloop en warm water | Granica zasilania, wybieg pompy i CWU | Limite di mandata, postcircolazione pompa e ACS |
| entry `ga306/Counters` | Burner counters since reset (I40, I41) | Compteurs brûleur depuis la remise à zéro (I40, I41) | Brennerzähler seit Rücksetzung (I40, I41) | Brandertellers sinds reset (I40, I41) | Liczniki palnika od resetu (I40, I41) | Contatori bruciatore dall'azzeramento (I40, I41) |

Six new comment strings, each language under its own heading at the end of `src/<lang>.yaml`
("proposed 2026-12-20, not yet accepted"): the three message comments and the comments of P51,
I40 and I41. New terms: "since reset" (« depuis la remise à zéro », "seit Rücksetzung", "sinds
reset", "od resetu", "dall'azzeramento") and "info value" for I40 / I41 (« valeur
d'information », "Anlagenwert", "installatiewaarde", "wartość informacyjna", "valore info"), the
last as for `i40` / `i41` of `08.w.ob`. No vendor source for "since reset" in any language: the
reporter's own wording (German "seit Reset"). The six comment strings stay provisional.

## WTC-GB, settings that share a byte, `InstallerParameters6` and `7` of `bc1` to `bc4` (labels accepted 2026-12-24)

Record: [bc-packed-parameters.md](bc-packed-parameters.md). P14, P15 and P40 take the labels accepted for
`08.w.ob`, P51 that of `ga306`. The thirteen labels below were proposed on 2026-12-24 and accepted by the owner
the same day, on the French texts. The other languages follow them. The comment strings in `src/<lang>.yaml`
stay provisional.
Three of them, values of P17, went with that field the same day.

| Where | en | fr | de | nl | pl | it |
|---|---|---|---|---|---|---|
| value `OperationSignal` | Operation signal | Signal de fonctionnement | Betriebsmeldung | Bedrijfsmelding | Sygnał pracy | Segnale di funzionamento |
| value `FaultSignal` | Fault signal | Report de défaut | Störmeldung | Storingsmelding | Sygnał usterki | Segnale di guasto |
| value `HeatingPump` | Heating pump | Circulateur de chauffage | Heizkreispumpe | Verwarmingspomp | Pompa obiegu grzewczego | Pompa riscaldamento |
| value `CirculationPumpByRoomUnit` | Circulation pump by the room unit | Circulateur de bouclage ECS via WCM-FS | Zirkulationspumpe über WCM-FS | Circulatiepomp via WCM-FS | Pompa cyrkulacyjna przez WCM-FS | Pompa di ricircolo tramite WCM-FS |
| value `HeatingPumpByRoomUnit` | Heating pump by the room unit | Circulateur de chauffage via WCM-FS | Heizkreispumpe über WCM-FS | Verwarmingspomp via WCM-FS | Pompa obiegu grzewczego przez WCM-FS | Pompa riscaldamento tramite WCM-FS |
| value `ContinuousVoltage` | Continuous voltage | Tension continue | Dauerspannung | Continue spanning | Napięcie ciągłe | Tensione continua |
| field `frostprotectiontemp` | Frost protection of the installation (P23) | Protection hors-gel de l'installation (P23) | Anlagenfrostschutz (P23) | Vorstbeveiliging installatie (P23) | Ochrona instalacji przed zamarzaniem (P23) | Protezione antigelo impianto (P23) |
| field `pumpcontrolinterval` | Pump control interval (P49) | Pas de régulation du circulateur (P49) | Regelintervall Pumpe (P49) | Regelinterval pomp (P49) | Interwał regulacji pompy (P49) | Intervallo regolazione pompa (P49) |
| entry `bc1/InstallerParameters6` | Pump control, hot-water switching difference | Régulation du circulateur, différentiel ECS | Pumpenregelung, Schaltdifferenz Warmwasser | Pompregeling, schakeldifferentieel warm water | Regulacja pompy, histereza CWU | Regolazione pompa, differenziale ACS |
| entry `bc1/InstallerParameters7` | Frost protection, inputs and outputs | Hors-gel, entrées et sorties | Frostschutz, Ein- und Ausgänge | Vorstbeveiliging, in- en uitgangen | Ochrona przed zamarzaniem, wejścia i wyjścia | Antigelo, ingressi e uscite |

## WTC-GB, `InstallerParameters8` and `9` of `bc1` to `bc4` (labels accepted 2026-12-24)

Record: [bc-packed-parameters.md](bc-packed-parameters.md). The other fields and values take labels accepted for
other automats; `BurnerLock` was accepted on 2026-12-24 with the field then withdrawn. These nine were accepted by the
owner the same day, on the French texts; the other languages follow them.
`StandbyFrostProtection` was in the lists of the hypotheses already.

| Where | en | fr | de | nl | pl | it |
|---|---|---|---|---|---|---|
| value `HeatingReducedNormal` | Heating reduced / normal | Chauffage réduit / normal | Heizung Absenk / Normal | Verwarming verlaagd / normaal | Ogrzewanie obniżone / normalne | Riscaldamento ridotto / normale |
| value `StandbyFrostProtection` | Standby with frost protection | Veille avec protection hors-gel | Standby mit Frostschutz | Stand-by met vorstbeveiliging | Czuwanie z ochroną przed zamarzaniem | Standby con protezione antigelo |
| value `BurnerRating` | By burner rating | Selon la puissance du brûleur | Nach Brennerleistung | Volgens brandervermogen | Według mocy palnika | Secondo la potenza del bruciatore |
| value `FlowReturnDifference` | By flow / return difference | Selon l'écart départ / retour | Nach Spreizung Vorlauf / Rücklauf | Volgens verschil vertrek / retour | Według różnicy zasilanie / powrót | Secondo la differenza mandata / ritorno |
| value `LowLossHeader` | By low-loss header | Selon la bouteille de découplage | Nach hydraulischer Weiche | Volgens evenwichtsfles | Według sprzęgła hydraulicznego | Secondo il separatore idraulico |
| value `PlateHeatExchanger` | By plate heat exchanger | Selon l'échangeur à plaques | Nach Plattenwärmetauscher | Volgens platenwisselaar | Według wymiennika płytowego | Secondo lo scambiatore a piastre |
| field `pumpcontrolmode` | Pump control mode (P43) | Mode de régulation du circulateur (P43) | Art der Pumpenregelung (P43) | Soort pompregeling (P43) | Tryb regulacji pompy (P43) | Modo di regolazione pompa (P43) |
| entry `bc1/InstallerParameters8` | Gas type, pump control mode, outside sensor correction, eBUS supply | Type de gaz, mode du circulateur, correction de sonde, alimentation eBUS | Gasart, Pumpenregelung, Fühlerkorrektur, eBUS-Speisung | Gassoort, pompregeling, voelercorrectie, eBus-voeding | Rodzaj gazu, regulacja pompy, korekta czujnika, zasilanie eBUS | Tipo di gas, regolazione pompa, correzione sonda, alimentazione eBUS |
| entry `bc1/InstallerParameters9` | Functions of MFA1, H1 and H2 (without flue-gas damper) | Fonctions de MFA1, H1 et H2 (sans clapet de fumées) | Funktionen MFA1, H1 und H2 (ohne Abgasklappe) | Functies MFA1, H1 en H2 (zonder rookgasklep) | Funkcje MFA1, H1 i H2 (bez klapy spalin) | Funzioni di MFA1, H1 e H2 (senza serranda fumi) |

## Three messages by a contributor (2026-12-24, 4.4.0)

Labels from DanielKnoop's pull requests, in the six languages.

| Where | en | fr | de | nl | pl | it |
|---|---|---|---|---|---|---|
| entry `fs1/RoomSensorCorrection` | Room sensor correction | Correction de la sonde d’ambiance | Raumfühlerkorrektur | Correctie ruimtetemperatuursensor | Korekta czujnika pokojowego | Correzione della sonda ambiente |
| entry `wrsol/CollectorPowerRaw` (4.4.0 only; then `CollectorPower`, its label unchanged) | Collector power raw value | Puissance capteurs brute | Kollektorleistung (Rohwert) | Collectorvermogen (ruw) | Moc kolektora (surowa) | Potenza collettore (grezza) |
| entry `wrsol/ErrorBits` | Solar controller error bits | Bits d’erreur du régulateur solaire | Fehlerbits Solarregler | Foutbits zonneregelaar | Bity błędów regulatora solarnego | Bit di errore regolatore solare |

Label of the device at `1c` (2026-12-24), without "room unit": the heating module of the circuit may be the
one that answers. Accepted by the owner on 2026-12-24.

| Where | en | fr | de | nl | pl | it |
|---|---|---|---|---|---|---|
| device `room4` (`fs4`) | Heating circuit 4 | Circuit de chauffage 4 | Heizkreis 4 | Stookkring 4 | Obieg grzewczy 4 | Circuito di riscaldamento 4 |
