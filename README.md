# RestaurantPro (restaurant_platform)

Plateforme professionnelle de gestion de restaurant + website builder, en Django.
Développée par phases, vérifiées une par une. Un seul restaurant pour l'instant ;
l'architecture est conçue pour évoluer vers du multi-restaurant (SaaS) plus tard.

## Installation sous Windows

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Le site s'ouvre sur http://127.0.0.1:8000 et l'administration sur http://127.0.0.1:8000/admin.

## Lancer les tests

```bat
python manage.py test
```

## Phases

| Phase | Contenu | État |
|---|---|---|
| 1 | Architecture Django, configuration, comptes/rôles/permissions | ✅ fait |
| 2 | Authentification, login/logout, middleware de permissions | à venir |
| 3 | Dashboard administratif (sidebar, header, tableaux) | à venir |
| 4 | Website Builder + Media Manager | à venir |
| 5 | Thèmes, animations, site vitrine | à venir |
| 6 | Menu et catégories | à venir |
| 7 | Commandes et panier | à venir |
| 8 | Tables et réservations | à venir |
| 9 | Cuisine (Kitchen Display) | à venir |
| 10 | Employés et clients | à venir |
| 11 | Stocks et fournisseurs | à venir |
| 12 | Paiements (MonCash, NatCash) et finances | à venir |
| 13 | Notifications et statistiques | à venir |
| 14 | Tests complets, documentation | à venir |

## Règles du projet

- Aucun montant simulé : les paiements restent inactifs tant que les clés API ne sont pas fournies.
- Chiffre d'affaires ≠ bénéfice : les modules financiers séparent entrées et sorties.
- Toutes les validations métier sont côté serveur ; le frontend n'est jamais une garantie.
- Les données de démonstration sont clairement identifiées et supprimables.
