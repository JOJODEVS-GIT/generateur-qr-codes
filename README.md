# 📱 Générateur de QR Codes

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white)
![qrcode](https://img.shields.io/badge/qrcode-PIL-FF6384)

## 📖 Description

Générateur de **QR codes en ligne** : texte, URL, Wi-Fi, email, téléphone ou SMS, avec couleurs, taille et niveau de correction d'erreur personnalisables, et export **PNG / SVG**.

Le projet a été **migré d'un outil desktop Python (Tkinter) vers une application web Flask** : la génération se fait côté serveur (Python + `qrcode`), avec une interface web moderne et un aperçu en direct.

## 🔗 Démo

- **Site en ligne :** https://generateur-qr-codes.vercel.app

## 🛠️ Technologies

- **Python 3** + **Flask** (backend & rendu du QR côté serveur)
- **qrcode[pil]** (génération PNG) + SVG
- Interface web (HTML/CSS/JS) avec aperçu en direct
- Déployé en **serverless** sur Vercel

## ✨ Fonctionnalités

- 6 types de contenu : Texte, URL, Wi-Fi, Email, Téléphone, SMS
- 🎨 Couleurs (QR + fond), taille et niveau de correction d'erreur (L/M/Q/H)
- 👁️ Aperçu en direct
- ⬇️ Export **PNG** et **SVG**
- 📱 100 % responsive

## 🚀 Lancer en local

```bash
pip install -r requirements.txt
python api/index.py   # http://localhost:5001
```

## 👤 Auteur

**Josué Hounkanrin** — JOJO.DEV's
Développeur Full-Stack · Cotonou, Bénin
🔗 [Portfolio](https://jojo-devs.vercel.app) · [GitHub](https://github.com/JOJODEVS-GIT)
