# 15 câu PARSER (A) sai, G đúng trong 100 câu đầu E2

## hqa-19
Câu hỏi: Which writer was from England, Henry Roth or Robert Erskine Childers?
Vàng: ['Robert Erskine Childers DSC']
PARSER trả lời: Robert Erskine Childers was from England (or British). Henry Roth was an American novelist and short story writer. Based on the available evidence, Robert Erskine Childers is the writer who was from England. (đúng=False) | F: Robert Erskine Childers | G: Robert Erskine Childers
Đoạn vàng:
- Henry Roth :: Henry Roth (February 8, 1906 – October 13, 1995) was an American novelist and short story writer.
- Robert Erskine Childers :: Robert Erskine Childers DSC (25 June 1870 – 24 November 1922), universally known as Erskine Childers, was a British writer, whose works included the influential novel "The Riddle of the Sands", and a Fenian revolutionary who smuggled guns to Ireland in his sailing yacht "Asgard". He was executed by the authorities of the nascent Irish Free State during the Irish Civil War. He was the son of British Orientalist scholar Robert Caesar Childers; the cousin of Hugh Childers and Robert Barton; and the father of the fourth President of Ireland, Erskine Hamilton Childers.
Diễn biến:
1. q: Henry Roth or Robert Erskine Childers, which writer was from England?
   chunk 0 [tới lead]: json
{"evidence": "Robert Erskine Childers DSC (25 June 1870 – 24 November 1922), universally known as Erskine Childers, was a British writer...", "answer": "Robert Erskine Childers"}

2. q: Henry Roth nationality birthplace or Robert Erskine Childers nationality birthplace England Ireland
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Paragraph 13: Robert Childers Barton (4 March 1881 – 10 August 1975) was an Irish nationalist, politician and farmer... His double first cousin and close friend was Robert Erskine Childers.", "answer": "Unknown"}

3. q: Henry Roth writer nationality or Robert Erskine Childers writer nationality England Ireland
   chunk 0 [tới lead]: json
{"evidence": "Paragraph 13: \"Robert Childers Barton (4 March 1881 – 10 August 1975) was an Irish nationalist, politician and farmer... His double first cousin and close friend was Robert Erskine Childers.\"", "answer": "Ireland"}

4. q: Henry Roth or Robert Erskine Childers, where were they born from which country?
   chunk 0 [tới lead]: json
{"evidence": "Henry Roth (February 8, 1906 – October 13, 1995) was an American novelist and short story writer.", "answer": "United States"}

5. q: Robert Erskine Childers England Ireland British writer birthplace

## hqa-25
Câu hỏi: Who was the writer of These Boots Are Made for Walkin' and who died in 2007?
Vàng: ['Barton Lee Hazlewood']
PARSER trả lời: Lee Hazlewood was the writer of "These Boots Are Made for Walkin'" and he died in 2007 (specifically on August 4, 2007). He was an American country and pop singer, songwriter, and record producer who wrote the song that became a #1 hit when recorded by Nancy Sinatra in 1966. (đúng=False) | F: Lee Hazlewood | G: Lee Hazlewood
Đoạn vàng:
- Lee Hazlewood :: Barton Lee Hazlewood (July 9, 1929 – August 4, 2007) was an American country and pop singer, songwriter, and record producer, most widely known for his work with guitarist Duane Eddy during the late 1950s and singer Nancy Sinatra in the 1960s.
- These Boots Are Made for Walkin' :: "These Boots Are Made for Walkin' is a hit song written by Lee Hazlewood and recorded by Nancy Sinatra. It charted January 22, 1966 and reached No. 1 in the United States "Billboard" Hot 100 and in the UK Singles Chart.
Diễn biến:
1. q: These Boots Are Made for Walkin' writer author composer
   chunk 0 [tới lead]: json
{"evidence": "\"Boots is a 1966 debut studio album by Nancy Sinatra. The album was produced by Lee Hazlewood. Billy Strange was the arranger and conductor. The album is titled after the song on the album \"These Boots Are Made for Walkin\", which became a #1 hit for Sinatra.\"", "answer": "Lee Hazlewood (producer), Billy Strange (arranger/conductor)"}

   chunk 1 [tới lead]: json
{"evidence": "\"She is the elder daughter of Frank Sinatra and Nancy (Barbato) Sinatra, and is widely known for her 1966 signature hit \"These Boots Are Made for Walkin'.\"", "answer": "Nancy Sinatra"}

   chunk 2 [tới lead]: json
{"evidence": "\"These Boots Are Made for Walkin' is a hit song written by Lee Hazlewood and recorded by Nancy Sinatra.\"", "answer": "Lee Hazlewood"}

2. q: died 2007 musician singer songwriter Lee Hazlewood Frank Sinatra
   chunk 0 [tới lead]: json
{"evidence": "Barton Lee Hazlewood (July 9, 1929 – August 4, 2007) was an American country and pop singer, songwriter, and record producer, most widely known for his work with guitarist Duane Eddy during the late 1950s and singer Nancy Sinatra in the 1960s.", "answer": "Barton Lee Hazlewood"}


## 2wiki-2184
Câu hỏi: Who is the mother-in-law of Countess Claudine Rhédey Von Kis-Rhéde?
Vàng: ['Henriette von Nassau-Weilburg', 'Princess Henriette of Nassau-Weilburg', 'Henriette of Nassau-Weilburg']
PARSER trả lời: No answer found (đúng=False) | F: Information not provided | G: Princess Henriette of Nassau-Weilburg
Đoạn vàng:
- Countess Claudine Rhédey von Kis-Rhéde :: Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841)was the Hungarian wife of Duke Alexander of Württemberg.Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.
- Duke Alexander of Württemberg (1804–1885) :: Duke Alexander Paul Ludwig Konstantin of Württemberg (9 September 1804, Saint Petersburg – 4 July 1885 Tüffer) was the father of Francis, Duke of Teck and the grandfather of Mary of Teck, wife of George V of the United Kingdom.His father was Duke Louis of Württemberg, brother of King Frederick I of Württemberg and Empress Maria Feodorovna of Russia.His mother was Princess Henriette of Nassau-Weilburg, a great-granddaughter of George II of Great Britain through his eldest daughter Anne, Princess of Orange.
Diễn biến:
1. q: Countess Claudine Rhédey Von Kis-Rhéde mother-in-law family relationships
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg. Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Countess Claudine Rhédey von Kis-Rhéde was the mother-in-law of George V of the United Kingdom."}

2. q: Countess Claudine Rhédey Von Kis-Rhéde husband father-in-law family tree relatives
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841)was the Hungarian wife of Duke Alexander of Württemberg.Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Duke Alexander of Württemberg; Francis, Duke of Teck; Mary of Teck"}

3. q: Duke Alexander of Württemberg parents mother father-in-law Countess Claudine
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg.", "answer": "Unknown"}

4. q: Duke Alexander of Württemberg mother father-in-law relationship Countess Claudine Rhédey
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg.", "answer": "Countess Claudine Rhédey is the mother-in-law of Duke Alexander of Württemberg"}

5. q: Duke Alexander of Württemberg parents mother-in-law Countess Claudine Rhédey von Kis-Rhéde
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg.", "answer": "Unknown"}

6. q: Countess Claudine Rhédey von Kis-Rhéde husband father-in-law mother-in-law family relationships
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg. Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Husband: Duke Alexander of Württemberg; Father-in-law: George V of the United Kingdom; Mother-in-law: Unknown (Mary of Teck's moth
7. q: Countess Claudine Rhédey von Kis-Rhéde husband parents mother-in-law
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg. Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Husband: Duke Alexander of Württemberg; Parents: Unknown; Mother-in-law: Unknown"}

8. q: Countess Claudine Rhédey von Kis-Rhéde husband wife mother-in-law father-in-law
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg.", "answer": "Husband: Duke Alexander of Württemberg; Wife: Countess Claudine Rhédey von Kis-Rhéde"}

9. q: Countess Claudine Rhédey von Kis-Rhéde husband father-in-law mother-in-law relationship
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841)was the Hungarian wife of Duke Alexander of Württemberg.Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Husband: Duke Alexander of Württemberg; Father-in-law: George V of the United Kingdom"}

10. q: Duke Alexander of Württemberg parents mother Countess Claudine Rhédey von Kis-Rhéde family tree
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg.Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Countess Claudine Rhédey von Kis-Rhéde was the mother of Francis, Duke of Teck. Her husband was Duke Alexander of Württemberg."}
``
11. q: Countess Claudine Rhédey von Kis-Rhéde husband parents mother-in-law father-in-law
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg. Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Husband: Duke Alexander of Württemberg; Parents: Unknown; Mother-in-law: Unknown; Father-in-law: Unknown"}

12. q: Countess Claudine Rhédey von Kis-Rhéde husband father-in-law mother-in-law relationship family tree
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg. Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Countess Claudine Rhédey von Kis-Rhéde was the wife of Duke Alexander of Württemberg; her son Francis, Duke of Teck, was the fathe
13. q: Countess Claudine Rhédey von Kis-Rhéde husband mother-in-law father-in-law
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841) was the Hungarian wife of Duke Alexander of Württemberg.", "answer": "Husband: Duke Alexander of Württemberg"}

14. q: Countess Claudine Rhédey von Kis-Rhéde husband mother-in-law father-in-law relationship
   chunk 1 [tới lead]: json
{"evidence": "Countess Claudine Rhédey von Kis-Rhéde (baptised 21 September 1812 – 1 October 1841)was the Hungarian wife of Duke Alexander of Württemberg.Her son, Francis, Duke of Teck, was the father of Mary of Teck, queen consort to George V of the United Kingdom.", "answer": "Husband: Duke Alexander of Württemberg; Mother-in-law: Mary of Teck (wife of George V); Father-in-law: George V"}


## 2wiki-7612
Câu hỏi: Which film has the director born earlier, The Mexican Spitfire'S Baby or Chhalia?
Vàng: ["The Mexican Spitfire'S Baby", "Mexican Spitfire's Baby", "The Mexican Spitfire's Baby"]
PARSER trả lời: No answer found (đúng=False) | F: The Mexican Spitfire's Baby | G: The Mexican Spitfire's Baby
Đoạn vàng:
- The Mexican Spitfire's Baby :: The Mexican Spitfire's Baby is a 1941 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts and Jerome Cady.It is the sequel to the 1940 film" Mexican Spitfire Out West".The film stars Lupe Vélez, Leon Errol, Charles' Buddy' Rogers, ZaSu Pitts, Elisabeth Risdon and Fritz Feld.The film was released on November 28, 1941, by RKO Pictures.
- Chhalia :: Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.It stars Raj Kapoor, Nutan, Pran, Rehman and Shobhna Samarth.The story is loosely based on the" White Nights" written by Fyodor Dostoyevsky, but is focused on the issue of estranged wives and children in the aftermath of Partition.Chhalia was shot in black- and- white.Music by Kalyanji- Anandji, played a part in the film's box office success.
- Leslie Goodwins :: Leslie Goodwins( 17 September 1899 – 8 January 1969) was an English film director and screenwriter.He directed nearly 100 films between 1926 and 1967.His 1936 film" Dummy Ache" was nominated for an Academy Award in 1936 for Best Short Subject( Two- Reel).His 1937 film" Should Wives Work?" was also nominated for an Academy Award in the same category.He was born in London, England and he died in Hollywood, California.
- Manmohan Desai :: Manmohan Desai( 26 February 1937 – 1 March 1994) was a producer and director of Indian movies.
Diễn biến:
1. q: The Mexican Spitfire's Baby director or Chhalia director
   chunk 0 [tới lead]: json
{"evidence": "Paragraph 25: Mexican Spitfire at Sea is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts and Jerome Cady.\nParagraph 13: Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Mexican Spitfire's Baby was directed by Leslie Goodwins; Chhalia was directed by Manmohan Desai"}

   chunk 2 [tới lead]: json
{"evidence": "The Mexican Spitfire's Baby is a 1941 American comedy film directed by Leslie Goodwins", "answer": "Leslie Goodwins"}

2. q: Leslie Goodwins birth date or Manmohan Desai birth date
   chunk 0 [tới lead]: json
{"evidence": "Leslie Goodwins( 17 September 1899 – 8 January 1969) was an English film director and screenwriter.", "answer": "17 September 1899"}

   chunk 1 [BỊ LOẠI]: json
{"evidence": "Mexican Spitfire's Elephant is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts.", "answer": "Unknown"}

3. q: Manmohan Desai birth year or born
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Unknown"}

   chunk 1 [tới lead]: json
{"evidence": "Manmohan Desai( 26 February 1937 – 1 March 1994) was a producer and director of Indian movies.", "answer": "1937"}

4. q: The Mexican Spitfire's Baby director or Chhalia director
   chunk 0 [tới lead]: json
{"evidence": "Paragraph 25: Mexican Spitfire at Sea is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts and Jerome Cady.\nParagraph 13: Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Mexican Spitfire's Baby was directed by Leslie Goodwins; Chhalia was directed by Manmohan Desai"}

   chunk 2 [tới lead]: json
{"evidence": "The Mexican Spitfire's Baby is a 1941 American comedy film directed by Leslie Goodwins", "answer": "Leslie Goodwins"}

5. q: Leslie Goodwins birth date or Manmohan Desai birth date
   chunk 0 [tới lead]: json
{"evidence": "Leslie Goodwins( 17 September 1899 – 8 January 1969) was an English film director and screenwriter.", "answer": "17 September 1899"}

   chunk 1 [BỊ LOẠI]: json
{"evidence": "Mexican Spitfire's Elephant is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts.", "answer": "Unknown"}

6. q: Manmohan Desai birth year or born
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Unknown"}

   chunk 1 [tới lead]: json
{"evidence": "Manmohan Desai( 26 February 1937 – 1 March 1994) was a producer and director of Indian movies.", "answer": "1937"}

7. q: The Mexican Spitfire's Baby director or Chhalia director
   chunk 0 [tới lead]: json
{"evidence": "Paragraph 25: Mexican Spitfire at Sea is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts and Jerome Cady.\nParagraph 13: Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Mexican Spitfire's Baby was directed by Leslie Goodwins; Chhalia was directed by Manmohan Desai"}

   chunk 2 [tới lead]: json
{"evidence": "The Mexican Spitfire's Baby is a 1941 American comedy film directed by Leslie Goodwins", "answer": "Leslie Goodwins"}

8. q: Leslie Goodwins birth date or Manmohan Desai birth date
   chunk 0 [tới lead]: json
{"evidence": "Leslie Goodwins( 17 September 1899 – 8 January 1969) was an English film director and screenwriter.", "answer": "17 September 1899"}

   chunk 1 [BỊ LOẠI]: json
{"evidence": "Mexican Spitfire's Elephant is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts.", "answer": "Unknown"}

9. q: Manmohan Desai birth year or born
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Unknown"}

   chunk 1 [tới lead]: json
{"evidence": "Manmohan Desai( 26 February 1937 – 1 March 1994) was a producer and director of Indian movies.", "answer": "1937"}

10. q: The Mexican Spitfire's Baby director or Chhalia director
   chunk 0 [tới lead]: json
{"evidence": "Paragraph 25: Mexican Spitfire at Sea is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts and Jerome Cady.\nParagraph 13: Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Mexican Spitfire's Baby was directed by Leslie Goodwins; Chhalia was directed by Manmohan Desai"}

   chunk 2 [tới lead]: json
{"evidence": "The Mexican Spitfire's Baby is a 1941 American comedy film directed by Leslie Goodwins", "answer": "Leslie Goodwins"}

11. q: Leslie Goodwins birth date or Manmohan Desai birth date
   chunk 0 [tới lead]: json
{"evidence": "Leslie Goodwins( 17 September 1899 – 8 January 1969) was an English film director and screenwriter.", "answer": "17 September 1899"}

   chunk 1 [BỊ LOẠI]: json
{"evidence": "Mexican Spitfire's Elephant is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts.", "answer": "Unknown"}

12. q: Manmohan Desai birth year or born
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Unknown"}

   chunk 1 [tới lead]: json
{"evidence": "Manmohan Desai( 26 February 1937 – 1 March 1994) was a producer and director of Indian movies.", "answer": "1937"}

13. q: The Mexican Spitfire's Baby director or Chhalia director
   chunk 0 [tới lead]: json
{"evidence": "Paragraph 25: Mexican Spitfire at Sea is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts and Jerome Cady.\nParagraph 13: Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Mexican Spitfire's Baby was directed by Leslie Goodwins; Chhalia was directed by Manmohan Desai"}

   chunk 2 [tới lead]: json
{"evidence": "The Mexican Spitfire's Baby is a 1941 American comedy film directed by Leslie Goodwins", "answer": "Leslie Goodwins"}

14. q: Leslie Goodwins birth date or Manmohan Desai birth date
   chunk 0 [tới lead]: json
{"evidence": "Leslie Goodwins( 17 September 1899 – 8 January 1969) was an English film director and screenwriter.", "answer": "17 September 1899"}

   chunk 1 [BỊ LOẠI]: json
{"evidence": "Mexican Spitfire's Elephant is a 1942 American comedy film directed by Leslie Goodwins and written by Charles E. Roberts.", "answer": "Unknown"}

15. q: Manmohan Desai birth year or born
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Chhalia is a 1960 Indian Bollywood drama film directed by Manmohan Desai.", "answer": "Unknown"}

   chunk 1 [tới lead]: json
{"evidence": "Manmohan Desai( 26 February 1937 – 1 March 1994) was a producer and director of Indian movies.", "answer": "1937"}


## 2wiki-10937
Câu hỏi: What is the place of birth of the director of film Wild Geese (Film)?
Vàng: ['Poland', 'POL', 'Polska', '🇵🇱', 'Polish', 'PL', 'Republic of Poland']
PARSER trả lời: No answer found (đúng=False) | F: Information not provided | G: Poland
Đoạn vàng:
- Wild Geese (film) :: Wild Geese is a lost 1927 silent film drama directed by Phil Goldstone and starring Belle Bennett and Russell Simpson.It was distributed by Tiffany-Stahl Pictures.
- Phil Goldstone :: Phil Goldstone (1893–1963) was a Polish-born American film producer and director.He was also a real estate developer in Palm Springs.Goldstone was involved with low-budget Poverty Row companies such as Majestic Pictures.
Diễn biến:
1. q: Wild Geese film director
   chunk 1 [tới lead]: json
{"evidence": "Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti", "answer": "Antonio Margheriti"}

2. q: Antonio Margheriti place of birth birthplace
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti", "answer": "Unknown"}

3. q: Antonio Margheriti biography birth
   chunk 1 [tới lead]: json
{"evidence": "Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti", "answer": "The document does not contain information about Antonio Margheriti's birth date or place."}

4. q: Margheriti born birthplace director
   chunk 1 [tới lead]: json
{"evidence": "Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti", "answer": "Antonio Margheriti"}

5. q: Italian film director born place
   chunk 2 [tới lead]: json
{"evidence": "Silvio Muccino( born April 14, 1982) is an Italian actor, film director and screenwriter.", "answer": "April 14, 1982"}

6. q: Antonio Margheriti birthplace born where
7. q: Margheriti director biography
   chunk 1 [tới lead]: json
{"evidence": "Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti and starring Lewis Collins in the first of their three mercenary war films.", "answer": "Antonio Margheriti"}

8. q: Italian director born place of birth
   chunk 2 [tới lead]: json
{"evidence": "Silvio Muccino( born April 14, 1982) is an Italian actor, film director and screenwriter.", "answer": "April 14, 1982"}

9. q: Wild Geese 1984 director biography
   chunk 1 [tới lead]: json
{"evidence": "Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti", "answer": "Antonio Margheriti"}

10. q: Antonio Margheriti born Italy
   chunk 1 [tới lead]: json
{"evidence": "Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti", "answer": "West German- Italian"}

11. q: Margheriti born where Italy film director
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Paragraph 54: Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti", "answer": "Unknown"}

12. q: Antonio Margheriti life biography birthplace
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti", "answer": "Unknown"}

13. q: Antonio Margheriti born
14. q: Margheriti born Italy film director biography
   chunk 1 [tới lead]: json
{"evidence": "\"Code Name: Wild Geese is a 1984 West German- Italian EuroWar film directed by Antonio Margheriti and starring Lewis Collins in the first of their three mercenary war films.\"", "answer": "Antonio Margheriti"}

15. q: Margheriti born where
16. q: Antonio Margheriti born place

## 2wiki-8702
Câu hỏi: Which song was released first, Backseat Freestyle or R U The Girl?
Vàng: ['R U the Girl', 'R U The Girl', 'I Bet']
PARSER trả lời: No answer found (đúng=False) | F: Backseat Freestyle | G: R U The Girl
Đoạn vàng:
- Backseat Freestyle :: " Backseat Freestyle" is a song by American rapper Kendrick Lamar.It was released as the third single from his second studio album" Good Kid, M.A.A.D City"( 2012) on October 22, 2012." Backseat Freestyle" was written by Lamar and Chauncey Hollis, and produced by Chauncey Hollis, under his stage name Hit- Boy.In 2019, it was used in the film" Waves", directed by Trey Edward Shults and produced by A24.
- R U the Girl :: R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.The series featured Tionne" T- Boz" Watkins and Rozonda" Chilli" Thomas, the remaining members of the all- girl R&B group TLC whose former member, Lisa" Left Eye" Lopes, died in a car crash in Honduras on April 25, 2002.Initially promoted as a contest to permanently replace Lopes 3 years after her death by TLC themselves, both Watkins and Thomas admitted that the winner of the contest would not be joining TLC full- time and would not be a full- time replacement member; the winner would only provide guest vocals
Diễn biến:
1. q: When was Backseat Freestyle released? When was R U The Girl released?
   chunk 3 [tới lead]: json
{"evidence": "\"Backseat Freestyle\" is a song by American rapper Kendrick Lamar. It was released as the third single from his second studio album \"Good Kid, M.A.A.D City\" (2012) on October 22, 2012.", "answer": "October 22, 2012"}

2. q: When was R U The Girl released? What is the release date of this song?
   chunk 3 [tới lead]: json
{"evidence": "\"R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.\"", "answer": "2005"}

3. q: R U The Girl song release date music artist
   chunk 0 [tới lead]: json
{"evidence": "\"Hurt Me Tomorrow\" is a song by Somali-Canadian artist K'naan from his fourth studio album\" Country, God or the Girl\".It was released as a digital download on 1 May 2012.", "answer": "Released on 1 May 2012 by artist K'naan"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.", "answer": "Michael Jackson and Paul McCartney"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "\"R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.The series featured Tionne\" T- Boz\" Watkins and Rozonda\" Chilli\" Thomas, the remaining members of the all- girl R&B group TLC whose former member, Lisa\" Left Eye\" Lopes, died in a car crash in Honduras on April 25, 2002.\"", "answer": "Unknown"}

4. q: R U The Girl single release year date
   chunk 0 [tới lead]: json
{"evidence": "\"Each and Every One\" is the second single by the British music duo Everything but the Girl, that reached# 28 in the UK charts in May 1984.", "answer": "May 1984"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney... It was released as the first single for Jackson's sixth solo album, \" Thriller\" ( 1982).", "answer": "1982"}

   chunk 3 [tới lead]: json
{"evidence": "The series featured Tionne\" T- Boz\" Watkins and Rozonda\" Chilli\" Thomas, the remaining members of the all- girl R&B group TLC whose former member, Lisa\" Left Eye\" Lopes, died in a car crash in Honduras on April 25, 2002. Initially promoted as a contest to permanently replace Lopes 3 years after her death by TLC themselves...", "answer": "2005"}

5. q: R U The Girl music single track release
   chunk 0 [tới lead]: json
{"evidence": "\"The Girl Who Lived Twice\" (2019).", "answer": "The Girl Who Lived Twice"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.The track was written by Jackson and produced by Jackson and Quincy Jones.It was released as the first single for Jackson's sixth solo album,\" Thriller\"( 1982).", "answer": "The Girl Is Mine"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "\"R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.\"", "answer": "Unknown"}

6. q: R U The Girl TLC song single release date
   chunk 3 [BỊ LOẠI]: json
{"evidence": "The series featured Tionne\" T- Boz\" Watkins and Rozonda\" Chilli\" Thomas, the remaining members of the all- girl R&B group TLC whose former member, Lisa\" Left Eye\" Lopes, died in a car crash in Honduras on April 25, 2002.", "answer": "Unknown"}

7. q: What song is R U The Girl? When did it come out?
   chunk 3 [tới lead]: json
{"evidence": "\"R U the Girl (also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.\"", "answer": "It is a reality series, not a song."}

8. q: R U The Girl music artist release year date
   chunk 0 [tới lead]: json
{"evidence": "\"Hurt Me Tomorrow\" is a song by Somali- Canadian artist K'naan from his fourth studio album\" Country, God or the Girl\".It was released as a digital download on 1 May 2012.", "answer": "1 May 2012"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.The track was written by Jackson and produced by Jackson and Quincy Jones.It was released as the first single for Jackson's sixth solo album,\" Thriller\"( 1982).", "answer": "1982"}

   chunk 3 [tới lead]: json
{"evidence": "\"R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.\"", "answer": "2005"}

9. q: Backseat Freestyle R U The Girl comparison release date which came first
   chunk 3 [tới lead]: json
{"evidence": "\" Backseat Frestyle\" was written by Lamar and Chauncey Hollis, and produced by Chauncey Hollis, under his stage name Hit-Boy.In 2019, it was used in the film\" Waves\", directed by Trey Edward Shults and produced by A24.\"", "answer": "Backseat Freestyle"}

10. q: R U The Girl single released year month day
   chunk 0 [tới lead]: json
{"evidence": "\"Each and Every One\" is the second single by the British music duo Everything but the Girl, that reached# 28 in the UK charts in May 1984.", "answer": "May 1984"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney... It was released as the first single for Jackson's sixth solo album, \" Thriller\" ( 1982).", "answer": "1982"}

   chunk 3 [tới lead]: json
{"evidence": "R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.", "answer": "2005"}

11. q: R U The Girl music release date year month day artist
   chunk 0 [tới lead]: json
{"evidence": "\"Hurt Me Tomorrow\" is a song by Somali- Canadian artist K'naan from his fourth studio album\" Country, God or the Girl\".It was released as a digital download on 1 May 2012.", "answer": "1 May 2012"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.", "answer": "Michael Jackson and Paul McCartney"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "\"R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.\"", "answer": "Unknown"}

12. q: R U The Girl single release date music track
   chunk 0 [tới lead]: json
{"evidence": "\"Hurt Me Tomorrow\" is a song by Somali- Canadian artist K'naan from his fourth studio album\" Country, God or the Girl\".It was released as a digital download on 1 May 2012.", "answer": "1 May 2012"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.The track was written by Jackson and produced by Jackson and Quincy Jones.It was released as the first single for Jackson's sixth solo album,\" Thriller\"( 1982).", "answer": "1982"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.", "answer": "Unknown"}

13. q: R U The Girl music release date year month day artist
   chunk 0 [tới lead]: json
{"evidence": "\"Hurt Me Tomorrow\" is a song by Somali- Canadian artist K'naan from his fourth studio album\" Country, God or the Girl\".It was released as a digital download on 1 May 2012.", "answer": "1 May 2012"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.", "answer": "Michael Jackson and Paul McCartney"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "\"R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.\"", "answer": "Unknown"}

14. q: R U The Girl single release date music track
   chunk 0 [tới lead]: json
{"evidence": "\"Hurt Me Tomorrow\" is a song by Somali- Canadian artist K'naan from his fourth studio album\" Country, God or the Girl\".It was released as a digital download on 1 May 2012.", "answer": "1 May 2012"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.The track was written by Jackson and produced by Jackson and Quincy Jones.It was released as the first single for Jackson's sixth solo album,\" Thriller\"( 1982).", "answer": "1982"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.", "answer": "Unknown"}

15. q: R U The Girl music release date year month day artist
   chunk 0 [tới lead]: json
{"evidence": "\"Hurt Me Tomorrow\" is a song by Somali- Canadian artist K'naan from his fourth studio album\" Country, God or the Girl\".It was released as a digital download on 1 May 2012.", "answer": "1 May 2012"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.", "answer": "Michael Jackson and Paul McCartney"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "\"R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.\"", "answer": "Unknown"}

16. q: R U The Girl single release date music track
   chunk 0 [tới lead]: json
{"evidence": "\"Hurt Me Tomorrow\" is a song by Somali- Canadian artist K'naan from his fourth studio album\" Country, God or the Girl\".It was released as a digital download on 1 May 2012.", "answer": "1 May 2012"}

   chunk 1 [tới lead]: json
{"evidence": "\"The Girl Is Mine\" is a song recorded by American singer Michael Jackson and English musician Paul McCartney.The track was written by Jackson and produced by Jackson and Quincy Jones.It was released as the first single for Jackson's sixth solo album,\" Thriller\"( 1982).", "answer": "1982"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "R U the Girl( also known as R U the Girl with T- Boz and Chilli) is an American reality series that aired on UPN in 2005.", "answer": "Unknown"}


## 2wiki-12374
Câu hỏi: Where was the place of death of Allah Verdi Mirza Farman Farmaian's father?
Vàng: ['Teheran', 'Tehran']
PARSER trả lời: No answer found (đúng=False) | F: Tehran | G: Tehran
Đoạn vàng:
- Allah Verdi Mirza Farman Farmaian :: Allah Verdi Mirza Farman Farmaianborn 1929 is the son of the deceased Qajar Persian nobleman Abdol Hossein Mirza Farmanfarma and his wife Hamdam Khanoum.He studied at Reed College undergraduate and obtained a Doctorate in Biology at Stanford University.A prominent academic in the United Stateshe was a professor and head of the Biology department at Rutgers University in New Jersey.He has two daughters:
- Abdol-Hossein Farman Farma :: Prince Abdol-Hossein Farman Farma (1857 – November, 1939) was one of the most prominent Qajar princes, and one of the most influential politicians of his time in Persia.He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.He was the 16th grandson of the Qajar crown prince Abbas Mirza.He fathered 26 sons and 13 daughters by 8 wives.He lived to see four sons of his first wife die within his lifetime.
Diễn biến:
1. q: Allah Verdi Mirza Farman Farman Farman father place of death
2. q: Allah Verdi Mirza biography father death place
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Paragraph 13: Manucher Mirza Farman Farmaian... He was the sixth son of Prince Abdol Hossein Mirza Farmanfarma and of Batoul Khanoum.\nParagraph 5: Khodadad Mirza Farman Farman Farmaian... During the Pahlavi dynasty era, he held the post of governor of the Central Bank of Iran. He however often dismissed the Shah as incompetent. He fled during the 1979 revolution in Iran to the West and to Londo
   chunk 2 [BỊ LOẠI]: json
{"evidence": "Allah Verdi Mirza Farman Farmaianborn 1929 is the son of the deceased Qajar Persian nobleman Abdol Hossein Mirza Farmanfarma and his wife Hamdam Khanoum.", "answer": "Unknown"}

3. q: Farman Farman Mirza death place location
   chunk 0 [tới lead]: json
{"evidence": "In 2003, Manucher died in Caracas and was buried in Oakland Cemetery in Sag Harbor, NY next to his brother Abol- Bashar Mirza Farman Farmaian.", "answer": "Caracas"}

   chunk 1 [tới lead]: json
{"evidence": "Maryam Firouz or Princess Maryam Farman Farmaian( 1914, in Kermanshah, Iran – 23 March 2008, in Tehran, Iran)", "answer": "Tehran"}

   chunk 2 [tới lead]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.", "answer": "Tehran"}

4. q: Allah Verdi Mirza father Nosrat Dowleh Firouz death place
5. q: Manucher Abol Bashar Mirza Farman Farmaian death place
   chunk 0 [tới lead]: json
{"evidence": "In 2003, Manucher died in Caracas and was buried in Oakland Cemetery in Sag Harbor, NY next to his brother Abol- Bashar Mirza Farman Farmaian.", "answer": "Caracas"}

6. q: Allah Verdi Mirza Farman Farmaian family father relationship
   chunk 0 [tới lead]: json
{"evidence": "Paragraph 13: Manucher Mirza Farman Farmaian... He was the sixth son of Prince Abdol Hossein Mirza Farmanfarma and of Batoul Khanoum.\nParagraph 25: Abol- Bashar Mirza Farman Farmaian is the son of the Qajar Persian nobleman Abdol Hossein Mirza Farmanfarma and his wife Batoul Khanoum.", "answer": "Abdol Hossein Mirza Farmanfarma"}

   chunk 2 [tới lead]: json
{"evidence": "Allah Verdi Mirza Farman Farmaianborn 1929 is the son of the deceased Qajar Persian nobleman Abdol Hossein Mirza Farmanfarma and his wife Hamdam Khanoum.", "answer": "Abdol Hossein Mirza Farmanfarma"}

7. q: Abdol Hossein Mirza Farmanfarma death place location year
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Khodadad Mirza Farman Farmaian (8 May 1928 – 16 December 2015) was the son of the Qajar Persian nobleman Abdol Hossein Mirza Farmanfarma and his wife Hamdam Khanoum.", "answer": "Unknown"}

   chunk 1 [tới lead]: json
{"evidence": "Maryam Firouz or Princess Maryam Farman Farmaian( 1914, in Kermanshah, Iran – 23 March 2008, in Tehran, Iran)", "answer": "Tehran, Iran"}

   chunk 2 [tới lead]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.", "answer": "Tehran, 1939"}

8. q: Abdol Hossein Mirza Farmanfarma died death place
   chunk 1 [tới lead]: json
{"evidence": "Maryam Firouz or Princess Maryam Farman Farmaian( 1914, in Kermanshah, Iran – 23 March 2008, in Tehran, Iran)", "answer": "Tehran"}

   chunk 2 [tới lead]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.", "answer": "Tehran"}

9. q: Abdol Hossein Mirza Farmanfarma 1857 death place
   chunk 2 [tới lead]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.", "answer": "Tehran"}

10. q: Prince Nosrat Dowleh Firouz Abdol Hossein Mirza Farmanfarma death
   chunk 2 [BỊ LOẠI]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857", "answer": "Unknown"}

11. q: Mirza Farmanfarma Abdol Hossein died where
   chunk 1 [tới lead]: json
{"evidence": "Maryam Firouz or Princess Maryam Farman Farmaian( 1914, in Kermanshah, Iran – 23 March 2008, in Tehran, Iran) was a daughter of Prince Abdol Hossein Mirza Farmanfarma and Batoul Khanoum.", "answer": "Tehran, Iran"}

12. q: Farmanfarma Abdol Hossein Mirza died location city
   chunk 1 [tới lead]: json
{"evidence": "Maryam Firouz or Princess Maryam Farman Farmaian( 1914, in Kermanshah, Iran – 23 March 2008, in Tehran, Iran) was a daughter of Prince Abdol Hossein Mirza Farmanfarma and Batoul Khanoum.", "answer": "Tehran"}

   chunk 2 [tới lead]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.", "answer": "Tehran"}

13. q: Prince Nosrat Dowleh Firouz Abdol Hossein Mirza Farmanfarma
   chunk 2 [tới lead]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857", "answer": "Prince Nosrat Dowleh Firouz was the father of Abdol-Hossein Farman Farma"}

14. q: Abdol-Hossein Farman Farma died death place location
   chunk 1 [tới lead]: json
{"evidence": "Maryam Firouz or Princess Maryam Farman Farmaian( 1914, in Kermanshah, Iran – 23 March 2008, in Tehran, Iran)", "answer": "Tehran"}

   chunk 2 [tới lead]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.", "answer": "Tehran"}

15. q: November 1939 died age 82 Tehran Abdol Hossein
   chunk 2 [tới lead]: json
{"evidence": "Prince Abdol-Hossein Farman Farma (1857 – November, 1939) was one of the most prominent Qajar princes... He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.", "answer": "Abdol-Hossein Farman Farma"}

16. q: Abdol-Hossein Farman Farma 1857 November 1939 death place Tehran
   chunk 2 [tới lead]: json
{"evidence": "He was born in Tehran to Prince Nosrat Dowleh Firouz in 1857, and died in November 1939 at the age of 82.", "answer": "Tehran"}


## hqa-54
Câu hỏi: Ellie Goulding worked with what other writers on her third studio album, Delirium?
Vàng: ['Max Martin, Savan Kotecha and Ilya Salmanzadeh']
PARSER trả lời: Ellie Goulding worked with Savan Kotecha, Ilya Salmanzadeh, Tove Lo, Max Martin, Ali Payami, Jonny Lattimer, Fraser T Smith, Richard Stannard, and Ash Howes on her third studio album Delirium. (đúng=False) | F: Max Martin, Savan Kotecha, and Ilya Salmanzadeh | G: Max Martin, Savan Kotecha, and Ilya Salmanzadeh
Đoạn vàng:
- On My Mind (Ellie Goulding song) :: "On My Mind" is a song by English singer Ellie Goulding from her third studio album "Delirium" (2015). It was released as the album's lead single on 17 September 2015. It was written by Goulding, Max Martin, Savan Kotecha and Ilya Salmanzadeh. "On My Mind" is an electropop and R&B song whose instrumentation consists of scratchy guitars, trap drums, slapped beats and sharp, syncopated electronica. Lyrically, "On My Mind" talks about a one-night stand with someone the protagonist shouldn't be with, having a dichotomy between heart and head. Though firmly denied by Goulding, many critics considered it an answer s
- Delirium (Ellie Goulding album) :: Delirium is the third studio album by English singer and songwriter Ellie Goulding, released on 6 November 2015 by Polydor Records. Music critics were generally impressed by the overall production of the record, although they were ambivalent in regards to its originality. It debuted at number three on the UK Albums Chart and the US "Billboard" 200, earning Goulding her highest-charting record in the latter country and her highest first-week sales figures in both territories. The album spawned three singles: "On My Mind", "Army" and "Something in the Way You Move".
Diễn biến:
1. q: Ellie Goulding Delirium album writers collaborators
   chunk 0 [tới lead]: json
{"evidence": "\"The song was written by Savan Kotecha, Ilya Salmanzadeh, Tove Lo, Max Martin and Ali Payami; the latter two also produced it.\" \"Goulding also collaborated with Jonny Lattimer on the singles 'Starry Eyed' and 'The Writer', and shared writing credits with Fraser T Smith on 'Your Biggest Mistake'.\" \"She collaborated with Richard Stannard and Ash Howes on 'Lights'\"", "answer": "Savan Kotecha,
   chunk 2 [tới lead]: json
{"evidence": "Goulding worked with several producers on the album, including Jim Eliot, Starsmith, Billboard, Justin Parker, MONSTA, Madeon and Mike Spencer, in addition to collaborating with artists such as Tinie Tempah and Calvin Harris.", "answer": "Jim Eliot, Starsmith, Billboard, Justin Parker, MONSTA, Madeon, Mike Spencer, Tinie Tempah, and Calvin Harris"}

   chunk 3 [tới lead]: json
{"evidence": "\"On My Mind\" is a song by English singer Ellie Goulding from her third studio album \"Delirium\" (2015). It was written by Goulding, Max Martin, Savan Kotecha and Ilya Salmanzadeh. ... The album spawned three singles: \"On My Mind\", \"Army\" and \"Something in the Way You Move\".", "answer": "Ellie Goulding, Max Martin, Savan Kotecha, and Ilya Salmanzadeh"}


## hqa-62
Câu hỏi: Who was born earlier, Emma Bull or Virginia Woolf?
Vàng: ['Adeline Virginia Woolf']
PARSER trả lời: Virginia Woolf was born earlier. She was born on January 25, 1882, while Emma Bull was born on December 13, 1954 — a difference of approximately 72 years. (đúng=False) | F: Virginia Woolf | G: Virginia Woolf
Đoạn vàng:
- Emma Bull :: Emma Bull (born December 13, 1954) is an American science fiction and fantasy author. Her novels include the Hugo- and Nebula-nominated "Bone Dance" and the urban fantasy "War for the Oaks". She is also known for a series of anthologies set in Liavek, a shared universe that she created with her husband Will Shetterly. As a singer, songwriter, and guitarist, she has been a member of the Minneapolis-based folk/rock bands Cats Laughing and The Flash Girls.
- Virginia Woolf :: Adeline Virginia Woolf (née Stephen; 25 January 1882 – 28 March 1941) was an English writer who is considered one of the foremost modernists of the twentieth century, and a pioneer in the use of stream of consciousness as a narrative device. Born in an affluent household in Kensington, London, she attended the King's College London and was acquainted with the early reformers of women's higher education.
Diễn biến:
1. q: Emma Bull birth date Virginia Woolf birth date
   chunk 0 [tới lead]: json
{"evidence": "Paragraph 4: Eugene Gladstone O'Neill (October 16, 1888 – November 27, 1953) was an American playwright and Nobel laureate in Literature.\nParagraph 5: Emma Bull (born December 13, 1954) is an American science fiction and fantasy author.", "answer": "Emma Bull was born on December 13, 1954. Virginia Woolf's birth date is not mentioned in the document."}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "Adeline Virginia Woolf (née Stephen; 25 January 1882 – 28 March 1941) was an English writer...", "answer": "Unknown"}

2. q: Virginia Woolf birth year born
   chunk 3 [tới lead]: json
{"evidence": "Adeline Virginia Woolf (née Stephen; 25 January 1882 – 28 March 1941) was an English writer...", "answer": "1882"}


## hqa-63
Câu hỏi: What was the Roud Folk Song Index of the nursery rhyme inspiring What Are Little Girls Made Of?
Vàng: ['821']
PARSER trả lời: 326 (đúng=False) | F: 326 | G: 821
Đoạn vàng:
- What Are Little Girls Made Of? :: "What Are Little Girls Made Of?" is episode seven of the of the American science fiction television series, "". It was first broadcast October 20, 1966, and repeated, two months later, on December 22, the first episode of the series to be repeated on NBC. It was written by Robert Bloch and directed by James Goldstone. The title of the episode is taken from the fourth line of the 19th century nursery rhyme, "What Are Little Boys Made Of?."
- What Are Little Boys Made Of? :: "What Are Little Boys Made Of?" is a popular nursery rhyme dating from the early 19th century. It has a Roud Folk Song Index number of 821.
Diễn biến:
1. q: What Are Little Girls Made Of nursery rhyme Roud Folk Song Index
   chunk 0 [BỊ LOẠI]: json
{"evidence": "\"What Are Little Girls Made Of?\" is episode seven of the of the American science fiction television series, \"\". It was first broadcast October 20, 1966, and repeated, two months later, on December 22, the first episode of the series to be repeated on NBC. It was written by Robert Bloch and directed by James Goldstone. The title of the episode is taken from the fourth line of the 19th century
   chunk 1 [tới lead]: json
{"evidence": "\"Billy Boy\" is a traditional folk song and nursery rhyme found in the United States. It has a Roud Folk Song Index number of 326.", "answer": "326"}


## 2wiki-4543
Câu hỏi: Where was the father of Eduardo Frei Ruiz-Tagle born?
Vàng: ['Santiago de Chile', 'Santiago']
PARSER trả lời: No answer found (đúng=False) | F: Chile | G: Santiago
Đoạn vàng:
- Eduardo Frei Ruiz-Tagle :: Eduardo Alfredo Juan Bernardo Frei Ruiz-Tagle (born June 24, 1942) is a Chilean politician and civil engineer who was President of Chile from 1994 to 2000.He was also a Senator, fulfilling the role of President of the Senate from 2006 to 2008.He attempted a comeback as the candidate of the ruling Concertación coalition for the 2009 presidential election, but was narrowly defeated.His father was Eduardo Frei Montalva, who was President of Chile from 1964 to 1970.
- Eduardo Frei Montalva :: Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.In his long political career, he was Minister of Public Works, president of his Christian Democratic Party, senator, President of the Senate, and the 28th president of Chile from 1964 to 1970.His eldest son, Eduardo Frei Ruiz-Tagle, also became president of Chile (1994–2000).Frei's Christian Democratic Party supported the Armed Forces intervention to remove his successor Salvador Allende from office in 1973, after the Chamber of Deputies, on August 22, 1973, accused Allende of violating the Constitution and called for his ov
Diễn biến:
1. q: Eduardo Frei Ruiz-Tagle father birthplace
   chunk 0 [BỊ LOẠI]: json
{"evidence": "His eldest son, Eduardo Frei Ruiz-Tagle, also became president of Chile (1994–2000).", "answer": "Unknown"}

2. q: Eduardo Frei Ruiz-Tagle Chile president family
   chunk 0 [tới lead]: json
{"evidence": "His eldest son, Eduardo Frei Ruiz-Tagle, also became president of Chile (1994–2000).", "answer": "Eduardo Frei Ruiz-Tagle"}

   chunk 3 [tới lead]: json
{"evidence": "His father was Eduardo Frei Montalva, who was President of Chile from 1964 to 1970.", "answer": "Eduardo Frei Montalva"}

3. q: Eduardo Frei Montalva birthplace born
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "Chile"}

4. q: Eduardo Frei Montalva born January 16 1911 birthplace Santiago
   chunk 0 [BỊ LOẠI]: {
"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.",
"answer": "Unknown"
}
5. q: Eduardo Frei Montalva biography birth early life Chilean politician
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "January 16, 1911"}

   chunk 3 [tới lead]: json
{"evidence": "Eduardo Alfredo Juan Bernardo Frei Ruiz-Tagle (born June 24, 1942) is a Chilean politician and civil engineer who was President of Chile from 1994 to 2000.His father was Eduardo Frei Montalva, who was President of Chile from 1964 to 1970.", "answer": "Eduardo Frei Montalva was the father of Eduardo Frei Ruiz-Tagle and served as President of Chile from 1964 to 1970."}

6. q: Eduardo Frei Montalva Santiago birthplace family history
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "Chile"}

7. q: Eduardo Frei Montalva biography born 1911 Chile political leader
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "January 16, 1911"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "His father was Eduardo Frei Montalva, who was President of Chile from 1964 to 1970.", "answer": "Unknown"}

8. q: Eduardo Frei Montalva early life born Santiago Chile
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "January 16, 1911"}

9. q: Eduardo Frei Montalva biography born Chilean politician history
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.In his long political career, he was Minister of Public Works, president of his Christian Democratic Party, senator, President of the Senate, and the 28th president of Chile from 1964 to 1970.", "answer": "Eduardo Frei Montalva was born on January 16, 1911."}

   chunk 3 [tới lead]: json
{"evidence": "His father was Eduardo Frei Montalva, who was President of Chile from 1964 to 1970.", "answer": "Eduardo Frei Montalva was the father of Eduardo Frei Ruiz-Tagle and served as President of Chile from 1964 to 1970."}

10. q: Eduardo Frei Montalva Santiago Chile born 1911
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "January 16, 1911"}

11. q: Eduardo Frei Montalva biography
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.In his long political career, he was Minister of Public Works, president of his Christian Democratic Party, senator, President of the Senate, and the 28th president of Chile from 1964 to 1970.His eldest son, Eduardo Frei Ruiz-Tagle, also became president of Chile (1994–2000).Frei's Christian Democra
   chunk 3 [tới lead]: json
{"evidence": "His father was Eduardo Frei Montalva, who was President of Chile from 1964 to 1970.", "answer": "Eduardo Frei Montalva was the father of Eduardo Frei Ruiz-Tagle and served as President of Chile from 1964 to 1970."}

12. q: Eduardo Frei Montalva born where Santiago Chile
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "Chile"}

13. q: Eduardo Frei Montalva Santiago Chile born
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "January 16, 1911"}

14. q: Eduardo Frei Montalva early life birthplace Santiago
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "Unknown"}

15. q: Eduardo Frei Montalva Santiago Chile
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader... On January 22, 1982, Frei was assassinated in Santiago, Chile.", "answer": "Eduardo Frei Montalva"}

   chunk 3 [tới lead]: json
{"evidence": "His father was Eduardo Frei Montalva, who was President of Chile from 1964 to 1970.", "answer": "Eduardo Frei Montalva"}

16. q: Eduardo Frei Montalva born Santiago Chile
   chunk 0 [tới lead]: json
{"evidence": "Eduardo Nicanor Frei Montalva(January 16, 1911 – January 22, 1982) was a Chilean political leader.", "answer": "January 16, 1911"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "Eduardo Alfredo Juan Bernardo Frei Ruiz-Tagle (born June 24, 1942) is a Chilean politician and civil engineer who was President of Chile from 1994 to 2000.", "answer": "Unknown"}


## hqa-70
Câu hỏi: Which of Tara Strong major voice role in animated series is an American animated television series based on the DC Comics fictional superhero team, the "Teen Titans"?
Vàng: ['Teen Titans Go!']
PARSER trả lời: Raven (đúng=False) | F: Teen Titans | G: Teen Titans Go!
Đoạn vàng:
- Teen Titans Go! (TV series) :: Teen Titans Go! is an American animated television series based on the DC Comics fictional superhero team, the "Teen Titans". The series was announced following the popularity of DC Nation's New Teen Titans shorts.
- Tara Strong :: Tara Strong (born Tara Lyn Charendoff; February 12, 1973) is a Canadian–American actress who has done voice work for numerous animations and video games and performed in various live-action productions. Many of her major voice roles include animated series such as "Rugrats", "The Powerpuff Girls", "The Fairly OddParents", "Drawn Together", "Teen Titans" and the spin-off series "Teen Titans Go!", and "", as well as video games such as "Mortal Kombat X", "Final Fantasy X-2", and the "" series. Her portrayals have garnered nominations in the Annie Awards and Daytime Emmys, and an award from the Academy of Interactive Arts & Sciences.
Diễn biến:
1. q: Tara Strong voice role Teen Titans animated series
   chunk 0 [tới lead]: json
{"evidence": "The series follows the adventures of a team of crime-fighting teenaged superheroes, consisting of the leader Robin (voiced by Scott Menville), foreign alien princess Starfire (voiced by Hynden Walch), the technological genius Cyborg (voiced by Khary Payton), the dark sorceress Raven (voiced by Tara Strong), and the green shapeshifter Beast Boy (voiced by Greg Cipes).", "answer": "Raven"}

   chunk 2 [tới lead]: json
{"evidence": "It stars Scott Menville, Hynden Walch, Khary Payton, Tara Strong, and Greg Cipes as the voices of the main characters.", "answer": "Tara Strong voiced a main character in Teen Titans"}

   chunk 3 [tới lead]: json
{"evidence": "\"Many of her major voice roles include animated series such as \"Rugrats\", \"The Powerpuff Girls\", \"The Fairly OddParents\", \"Drawn Together\", \"Teen Titans\" and the spin-off series \"Teen Titans Go!\"", "answer": "Teen Titans"}

   chunk 4 [tới lead]: json
{"evidence": "\"Many of her major voice roles include animated series such as \"Rugrats\", \"The Powerpuff Girls\", \"The Fairly OddParents\", \"Drawn Together\", \"Teen Titans\" and the spin-off series \"Teen Titans Go!\"", "answer": "Teen Titans"}


## 2wiki-7206
Câu hỏi: Where was the place of death of Juanita Jackson Mitchell's husband?
Vàng: ['City of Baltimore', 'Baltimore, Maryland', 'Charm City', 'Baltimore City', 'Baltimore']
PARSER trả lời: No answer found (đúng=False) | F: Baltimore City | G: Baltimore
Đoạn vàng:
- Juanita Jackson Mitchell :: Juanita Elizabeth Jackson Mitchell (January 2, 1913 – July 7, 1992) was born in Hot Springs, Arkansas and was the first African-American woman to practice law in Maryland.She was married to Clarence M. Mitchell, Jr., mother of two Maryland State Senators, and grandmother of one.
- Clarence Mitchell Jr. :: Clarence Maurice Mitchell Jr.(March 8, 1911 – March 19, 1984) was an American civil rights activist and was the chief lobbyist for the NAACP for nearly 30 years.He also served as a regional director for the organization.Mitchell, nicknamed "the 101st U.S. Senator", waged a tireless campaign on Capitol Hill, helping to secure passage of civil rights legislation in the 1950s and 1960s:the Civil Rights Act of 1957, the Civil Rights Act of 1960, the Civil Rights Act of 1964, the Voting Rights Act of 1965 and the Fair Housing Act ("Title VIII" of the Civil Rights Act of 1968).In 1969, he was awarded the Spingarn Medal by the 
Diễn biến:
1. q: Juanita Jackson Mitchell husband place of death
   chunk 1 [BỊ LOẠI]: json
{"evidence": "Juanita Elizabeth Jackson Mitchell (January 2, 1913 – July 7, 1992) was born in Hot Springs, Arkansas and was the first African-American woman to practice law in Maryland.", "answer": "Unknown"}

2. q: Juanita Jackson Mitchell
   chunk 1 [tới lead]: json
{"evidence": "Juanita Elizabeth Jackson Mitchell (January 2, 1913 – July 7, 1992) was born in Hot Springs, Arkansas and was the first African-American woman to practice law in Maryland.She was married to Clarence M. Mitchell, Jr., mother of two Maryland State Senators, and grandmother of one.", "answer": "Juanita Elizabeth Jackson Mitchell (January 2, 1913 – July 7, 1992)"}

   chunk 2 [tới lead]: json
{"evidence": "She was the elder sister of Juanita Quigley, who was also an actress, beginning in films at the age of three in 1934.", "answer": "Juanita Jackson Mitchell is not mentioned in the document; she is noted as the first African American female to actually practice law in Maryland in 1950."}

3. q: Clarence M. Mitchell Jr death place location
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects.", "answer": "Sharp Street Memorial United Methodist Church"}

4. q: Clarence Mitchell died funeral burial cemetery
5. q: Sharp Street Memorial United Methodist Church Clarence Mitchell
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects.", "answer": "The church was the location where Clarence Mitchell Jr. was honored by mourners on March 23, 1984."}

6. q: Sharp Street Memorial United Methodist Church location address city state
7. q: Sharp Street Memorial United Methodist Church Maryland
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects.", "answer": "The church was a location where mourners gathered for Clarence Mitchell Jr.'s funeral in 1984."}

8. q: Sharp Street Mitchell funeral service
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects.", "answer": "The funeral service was held at the Sharp Street Memorial United Methodist Church on March 23, 1984."}

9. q: Clarence Mitchell Jr. died 1984 hospital residence
10. q: Sharp Street Memorial United Methodist Church Baltimore Maryland
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects.", "answer": "The church was located in Baltimore City"}

11. q: Sharp Street Memorial United Methodist Church Baltimore City where did he die
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects.", "answer": "March 19, 1984"}

12. q: Sharp Street Memorial United Methodist Church Baltimore City location address
13. q: Sharp Street Memorial United Methodist Church Baltimore City residence home
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects.", "answer": "Sharp Street Memorial United Methodist Church is a residence home in Baltimore City"}

14. q: Sharp Street Memorial United Methodist Church residence home Baltimore City
   chunk 1 [tới lead]: json
{"evidence": "The main city court house in Baltimore City was renamed as the Clarence M. Mitchell Jr. Courthouse in 1985 in his honor.", "answer": "Clarence M. Mitchell Jr. Courthouse"}

15. q: Clarence M. Mitchell Jr. died 1984 Baltimore City
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects. The main city court house in Baltimore City was renamed as the Clarence M. Mitchell Jr. Courthouse in 1985 in his honor.", "answer": "Clarence M. Mitchell Jr. died on March 19, 1984"}

16. q: Sharp Street Memorial United Methodist Church Baltimore City place of death
   chunk 1 [tới lead]: json
{"evidence": "On March 23, 1984, the Sharp Street Memorial United Methodist Church overflowed with 2,500 mourners who gathered from around the country to pay their respects.", "answer": "Baltimore City"}


## hqa-75
Câu hỏi: What American professional Hawaiian surfer born 18 October 1992 won the Rip Curl Pro Portugal?
Vàng: ['John John Florence']
PARSER trả lời: John "John" Alexander Florence (đúng=False) | F: John John Florence | G: John John Florence
Đoạn vàng:
- MEO Rip Curl Pro Portugal :: MEO Rip Curl Pro Portugal formerly known as "Moche Rip Curl Pro Portugal" or "Rip Curl Pro Portugal" is a professional surfing competition of the ASP World Tour held every year in October at the Supertubos beach in Peniche, Portugal. The event was first founded in 2009 as "Rip Curl Search Portugal". The defending champion is the 2016 WSL champion, John John Florence who won the event in 2016.
- John John Florence :: John "John" Alexander Florence (born 18 October 1992) is an American professional surfer. He is known as "one of the most dominant Pipe surfers of his era" and has most recently won the title of 2016 World Surf League Men's Champion, thus naming him the best surfer in the world. He is the first Hawaiian champion since 3 times world champion Andy Irons.
Diễn biến:
1. q: American professional Hawaiian surfer born 18 October 1992 Rip Curl Pro Portugal
   chunk 3 [tới lead]: json
{"evidence": "John \"John\" Alexander Florence (born 18 October 1992) is an American professional surfer. He is known as \"one of the most dominant Pipe surfers of his era\" and has most recently won the title of 2016 World Surf League Men's Champion.", "answer": "John John Florence"}

2. q: John John Florence Rip Curl Pro Portugal winner
   chunk 0 [tới lead]: json
{"evidence": "The defending champion is the 2016 WSL champion, John John Florence who won the event in 2016.", "answer": "John John Florence"}

   chunk 3 [BỊ LOẠI]: json
{"evidence": "He is known as \"one of the most dominant Pipe surfers of his era\" and has most recently won the title of 2016 World Surf League Men's Champion, thus naming him the best surfer in the world.", "answer": "Unknown"}

3. q: John John Florence Rip Curl Pro Portugal 2016
   chunk 0 [tới lead]: json
{"evidence": "The defending champion is the 2016 WSL champion, John John Florence who won the event in 2016.", "answer": "John John Florence"}

   chunk 3 [tới lead]: json
{"evidence": "The MEO Rip Curl Pro Portugal 2016 was an event of the World Surf League for 2016 World Surf League Men's Championship Tour.", "answer": "John John Florence won the title of 2016 World Surf League Men's Champion."}


## 2wiki-1269
Câu hỏi: What nationality is Catherine Of Lorraine, Margravine Of Baden-Baden's father?
Vàng: ['Republic of France', 'FRA', 'FR', '🇫🇷', 'République française', 'French Republic', 'La France', 'France', 'fr']
PARSER trả lời: Based on the document evidence, Catherine Of Lorraine, Margravine Of Baden-Baden's father was Jacob, Margrave of Baden-Baden, and his nationality was German. (đúng=False) | F: German | G: French
Đoạn vàng:
- Catherine of Lorraine, Margravine of Baden-Baden :: Catherine of Lorraine (1407 – 1 March 1439) was Margravine of Baden-Baden by marriage to Margrave Jacob of Baden-Baden.She was the daughter of Duke Charles II of Lorraine and the countess Margaret of the Palatinate.She married on 25 July 1422 with Margrave Jacob of Baden-Baden.they had the following children:
- Charles II, Duke of Lorraine :: Charles II (11 September 1365 – 25 January 1431), called the Bold  was the Duke of Lorraine from 1390 to his death and Constable of France from 1418 to 1425.He is called Charles II because of a previous Charles, Duke of Lower Lorraine, despite the fact that his own duchy was that of Upper Lorraine; Lower Lorraine being subsumed in Brabant by his time.During his youth, he had been close to Philip II, Duke of Burgundy, and they were comrades in arms on several occasions.This proximity to Burgundy was largely a result of his father's moving away from the French court, the court to which the Lorrainer dukes had neared
Diễn biến:
1. q: Catherine Of Lorraine Margravine Of Baden-Baden father nationality
   chunk 0 [tới lead]: json
{"evidence": "She was the daughter of Duke Charles II of Lorraine and the countess Margaret of the Palatinate.", "answer": "French"}

   chunk 2 [tới lead]: json
{"evidence": "She was the daughter of Jacob, Margrave of Baden- Baden, and his wife Catherine of Lorraine.", "answer": "Jacob"}

2. q: Catherine Of Lorraine Margravine Of Baden-Baden father Jacob nationality German
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Catherine of Lorraine (1407 – 1 March 1439) was Margravine of Baden-Baden by marriage to Margrave Jacob of Baden-Baden.She was the daughter of Duke Charles II of Lorraine and the countess Margaret of the Palatinate.", "answer": "Unknown"}

   chunk 2 [tới lead]: json
{"evidence": "She was the daughter of Jacob, Margrave of Baden- Baden, and his wife Catherine of Lorraine.", "answer": "German"}

3. q: Jacob Margrave Baden-Baden nationality origin German European
   chunk 0 [tới lead]: json
{"evidence": "Catherine of Lorraine (1407 – 1 March 1439) was Margravine of Baden-Baden by marriage to Margrave Jacob of Baden-Baden.She was the daughter of Duke Charles II of Lorraine and the countess Margaret of the Palatinate.", "answer": "Jacob's nationality origin is not explicitly stated in the document, but his wife Catherine of Lorraine was from Lorraine and the Palatinate."}

   chunk 2 [tới lead]: json
{"evidence": "Margaret of Baden( 1431 – 24 October 1457) was a Margravine of Baden by birth and by marriage Margravine of Brandenburg- Ansbach and Brandenburg- Kulmbach.She was the daughter of Jacob, Margrave of Baden- Baden, and his wife Catherine of Lorraine.", "answer": "Jacob was the father of Margaret of Baden, who was born in 1431. The text does not explicitly state Jacob's nationality or origin."}

4. q: Charles II Duke Lorraine father nationality origin
   chunk 0 [BỊ LOẠI]: json
{"evidence": "His father's moving away from the French court, the court to which the Lorrainer dukes had neared in the past century and a half as they withdrew from the Holy Roman Empire, within which their duchy was still technically a vassal state.", "answer": "Unknown"}

5. q: Margrave Baden-Baden Jacob father nationality
   chunk 0 [BỊ LOẠI]: json
{"evidence": "Catherine of Lorraine (1407 – 1 March 1439) was Margravine of Baden-Baden by marriage to Margrave Jacob of Baden-Baden.She was the daughter of Duke Charles II of Lorraine and the countess Margaret of the Palatinate.", "answer": "Unknown"}

   chunk 2 [tới lead]: json
{"evidence": "She was the daughter of Jacob, Margrave of Baden- Baden, and his wife Catherine of Lorraine.", "answer": "German"}

