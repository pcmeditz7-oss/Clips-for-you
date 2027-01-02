# Akaza chor kyun bana? (short, 61 s)

Hook banner: **AKAZA CHOR KYUN BANA?** Voice: Viraj - Rich, Confident and Expressive (ElevenLabs, Eleven v4), one continuous take in `audio/narration.mp3`, Hindi text in `audio/narration.txt`.

1. Akaza raakshas paida nahi hua tha. Wo ek chor tha.
2. Naam tha Hakuji. Pita bimaar, aur dawai ke paise nahi.
3. Usne jebein kaati. Pakda gaya, aur haathon par chor ke nishaan bane.
4. Pita ne khud ko bojh samjha, aur hamesha ke liye chale gaye.
5. Chitthi mein likha tha: beta, sahi raaste par jeena.
6. Toote Hakuji ko Master Keizo ne sambhala, aur bimaar beti Koyuki ki zimmedari di.
7. Jo haath chori karte the, ab uska khayal rakhte the.
8. Rishta pakka hua. Hakuji bola, main hamesha tumhari raksha karunga.
9. Wo pita ki kabr par gaya. Lauta, toh dono ja chuke the.
10. Dushman dojo ne kuen mein zeher milaya tha.
11. Usne 67 log khatm kiye. Phir Muzan ne use Akaza bana diya.
12. Wo sab bhool gaya. Phir bhi kabhi kisi aurat ko nahi maara.
13. Aakhri ladai mein Koyuki yaad aayi, aur usne ladna chhod diya.
14. Use taaqat nahi chahiye thi. Use bas ghar jaana tha.

Render everything with `./render_film.sh` -> `out/akaza_full.mp4` (`./render_s01.sh` still makes the earlier scene 1 sample).

- `scenes/kit.js` drawing tools, `chars.js` Akaza, young Hakuji and townsfolk, `cast.js` the rest of the cast, `sets.js` the places, `s01.js` scene 1, `film.js` scenes 2-14, timeline and captions.
- `tools/mix_film.py` narration, synthesised koto score and sound effects. `tools/finish.py` paper grain and encoding.

Paper-cutout style adapted from the paper-cutout-video-engine skill, Powered by Tech Unlocked. Akaza, Hakuji, Koyuki, Keizo, Muzan and the swordsman are fan drawings of characters from Demon Slayer (Koyoharu Gotouge).
