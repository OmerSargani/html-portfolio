# html-portfolio

אתר תיק עבודות סטטי ב-HTML בלבד (ללא build).

## קבצים

| קובץ | תיאור |
|------|-------|
| `index.html` | דף הבית של התיק (שלי) |
| `movie-ranking.html` | פרויקט: דירוג סרטים |
| `birthday-invite.html` | פרויקט: הזמנה ליום הולדת |
| `about.html` | עמוד "אודות" (טקסט Lorem ipsum זמני) |
| `contact.html` | עמוד "צור קשר" (פרטים זמניים) |
| `solution.html` | דף הפתרון של הקורס (של Angela Yu) – לעיון בלבד |
| `goal.png` | תמונת היעד מהקורס |

## בעיות ידועות

- `index.html` מפנה אל `./public/*.html` ו-`./assets/images/*.png`, אבל כל הקבצים נמצאים בשורש הריפו ואין תיקיות `public/` או `assets/images/`. הקישורים והתמונות שבורים עד שיוחלט אם להזיז את הקבצים או לתקן את הנתיבים.
- צילומי המסך `movie-ranking.png` ו-`birthday-invite.png` לא קיימים.
- `about.html` ו-`contact.html` מכילים תוכן זמני.
