ANDROID GAMES STREAMLIT APP — DEPLOYMENT FILES

Upload these files to the ROOT of your GitHub repository:
1. streamlit_app.py
2. requirements.txt
3. AG_project.csv  (your existing dataset; keep the exact filename)

Then in Streamlit Community Cloud:
- Repository: madavedilokesh/Android-Games
- Branch: main
- Main file path: streamlit_app.py
- App URL: android-games-insights (or another available name)

The app reads AG_project.csv from the same folder as streamlit_app.py.
Do not rename the CSV unless you also update DATA_PATH in streamlit_app.py.

Note: The uploaded AG_project.csv currently contains 10,150 rows and 46 columns.
The README/project documents mention 6,142 games, so verify which dataset version
you want to publish and keep the public project description consistent.
