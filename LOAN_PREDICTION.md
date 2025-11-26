# Ethical analysis for loan prediction

**Columns:**

- nom
- prenom
- age
- taille
- poids
- sexe
- sport_licence
- niveau_etude
- region
- smoker
- nationalité_francaise
- revenu_estime_mois
- situation_familiale
- historique_credits
- risque_personnel
- date_creation_compte
- score_credit
- loyer_mensuel
- montant_pret

## Non suitables columns according RGPD rules

| Column | Reason | RGPD rule |
| :------| :------| :---------|
| smoker | non pertinent and illegal | Art. 9|
| poids | non pertinent et discriminant | Art. 9|

## Non suitable columns discrimination reason

| Column | Reason |
| :------| :------
| taille | non pertinent high discrimination level|
| sexe | Illegal bias|
| nationalite_francaise | high discrimination level |
| region | Geographical bias may increase discrimination level |
| situation_familiale | family status bias, discriminant |

## Columns that maybe used with caution (obsfuscation maybe)
| Column | Reason |
| :------| :------
| age | May influence decision for long term loan|
| niveau_etude | may cause a economic/social bias|
| sport_licence | if non correlable, remove |
| region | Geographical bias may increase discrimination level |
| risque_personnel | Only if data is already bias free |

## Missing datas

| Column | Reason |
| :------| :------
| historique_credit | First analysis reveal too much missing data, column removed|
| score_credit | First analysis reveal too much missing data, column removed

## Final proposition

| Column | Reason |
| :------| :------
| nom | Anonymisation required|
| prenom | Anonymisation required|
| revenu_estime_mois | Required, essential |
| loyer_mensuel | Required, essential |
| montant_pret | Required essential |

