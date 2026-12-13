# ds2002Capstone

## Reflection Questions

### 1. The Crosswalk - Safaa Mahbub

Which names failed to match, how did you fix them, and what would have happened to your answers if one ACC school had gone unmatched?

**Response:**

When matching ESPN team names with Bart Torvik team names, **11** ESPN team names initially failed to match after normalization: Adams State, American University, Loyola Maryland, Miami, Ole Miss, Texas A&M-Corpus Christi, UAlbany, UConn,Bethune-Cookman, Long Island University, and SE Louisiana. To address these mismatches, we manually mapped 10 teams to their corresponding Torvik names: American University to American, Bethune-Cookman to Bethune Cookman, Long Island University to LIU, Loyola Maryland to Loyola MD, Miami to Miami FL, Ole Miss to Mississippi, SE Louisiana to Southeastern Louisiana, Texas A&M-Corpus Christi to Texas AM Corpus Chris, UAlbany to Albany, and UConn to Connecticut. Adams State remained unmatched because it was not included in Bart Torvik's dataset of 365 Division I teams. Therefore, out of 166 ESPN teams, 165 teams were able to be matched to the torvik data. After applying these corrections, all 18 ACC teams had matching records in the crosswalk. If an ACC school had remained unmatched, its ESPN game results could not have been properly connected to its Torvik ratings. This would have affected analyses involving efficiency margins, strength of schedule, and other comparisons between game results and team ratings.

### 2. A Pipeline Decision - Norah Munoz

Choose one decision, such as how you handled unrated opponents, how you estimated possessions, or how you assigned game dates. What else could you have done, and how might your results have changed?

**Response:**

One decision we made was to convert the game dates from UTC to Eastern time. ESPN provides game start times in UTC, which means that some evening games show up as being played the next day. When we collected data from November 1 to December 12, we found that 129 out of 202 games had a different date after converting to Eastern time. We could have kept the original UTC dates, but this would have caused some games to be grouped under the wrong day and could have affected which Torvik ratings we used to predict game outcomes. We decided to use Eastern time so that our game dates would be accurate and consistent throughout the project.

### 3. Trust

If your pipeline ran automatically every morning for the rest of the season, what would break first, and how would you find out?

**Response:**

[Write your response here.]

### 4. Your Numbers and Torvik's

Describe a place where your own calculation and Torvik's rating told different stories. Which did you believe, and why?

**Response:**

[Write your response here.]

### 5. Teamwork

How did your team divide the work, and what would you change with another week?

**Response:**

[Write your response here.]
