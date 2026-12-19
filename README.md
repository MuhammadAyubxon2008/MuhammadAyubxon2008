<!-- Animatsion sarlavha (Typing SVG) -->
<div align="center">
  <a href="https://git.io/typing-svg">
    <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=26&pause=1000&color=38BDF8&center=true&vCenter=true&width=760&lines=Assalomu+alaykum%2C+men+MuhammadAyubxon!;Frontend+Developer;Minimalizm+va+Toza+Kod+tarafdori" alt="Typing SVG" />
  </a>
</div>

<!-- Ijtimoiy tarmoqlar va aloqa -->
<div align="center">
  <a href="https://t.me/muhammadayubxon_mw">
    <img src="https://img.shields.io/badge/Telegram-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white" />
  </a>
  <a href="https://github.com/YOUR_GITHUB_USERNAME">
    <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" />
  </a>
  <a href="mailto:YOUR_EMAIL@gmail.com">
    <img src="https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white" />
  </a>
</div>

<br/>

### 👨‍💻 Men haqimda

- 🔭 Hozirda zamonaviy **veb-ilovalar va interaktiv interfeyslar** yaratish ustida ishlayapman.
- 💻 Asosiy yo'nalishim: **Frontend Development** hamda **UI/UX dizayn**.
- ⚡ Qiziqishlarim: **Minimalistik brending, tizim arxitekturasi va interfeys animatsiyalari**.
- 🎯 Maqsadim: *Murakkab g'oyalarga sodda, tezkor va estetik frontend yechimlar topish.*

---

### 🛠 Texnologiyalar (Tech Stack)

<div align="left">
  <img src="https://skillicons.dev/icons?i=html,css,js,ts,react,git,github,vscode,figma&perline=5" />
</div>

---

### 📌 Tanlangan Loyihalar (Featured Projects)

| Loyiha | Ta'rif | Texnologiyalar |
| :--- | :--- | :--- |
| **[Loyiha Nomi 1](https://github.com/YOUR_GITHUB_USERNAME/repo1)** | Zamonaviy veb-sayt va moslashuvchan interfeys | `HTML` `CSS` `JavaScript` |
| **[Loyiha Nomi 2](https://github.com/YOUR_GITHUB_USERNAME/repo2)** | Interaktiv veb-ilova va komponentlar tizimi | `TypeScript` `React` `CSS` |

---

### 📊 GitHub Statistika

<div align="center">
  <img height="175em" src="https://github-readme-stats.vercel.app/api?username=YOUR_GITHUB_USERNAME&show_icons=true&theme=tokyonight&hide_border=true&include_all_commits=true&count_private=true"/>
  <img height="175em" src="https://github-readme-stats.vercel.app/api/top-langs/?username=YOUR_GITHUB_USERNAME&layout=compact&langs_count=6&theme=tokyonight&hide_border=true"/>
</div>

<br/>

<div align="center">
  <img src="https://github-readme-streak-stats.herokuapp.com/?user=YOUR_GITHUB_USERNAME&theme=tokyonight&hide_border=true" />
</div>

---

<div align="center">
  <img src="https://komarev.com/ghpvc/?username=YOUR_GITHUB_USERNAME&label=Profil+ko%27rishlar&color=38bdf8&style=flat-square" alt="Profile views" />
</div>


name: Generate 3D Contribution Graph

on:
  schedule:
    - cron: "0 */12 * * *"
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: write

    steps:
      - uses: actions/checkout@v4

      - uses: yoshi389111/github-profile-3d-contrib@0.7.1
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          USERNAME: ${{ github.repository_owner }}

      - name: Commit and push changes
        run: |
          git config --global user.name "github-actions[bot]"
          git config --global user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add -A
          git diff --staged --quiet || git commit -m "Update 3D contribution graph"
          git push
