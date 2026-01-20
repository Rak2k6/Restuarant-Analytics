
@echo off
echo Initializing Git Repository...
git init
git add .
git commit -m "Initial commit for Restaurant Analytics: Data Loading and EDA"
git branch -M main
git remote add origin https://github.com/Rak2k6/Restuarant-Analytics.git
git push -u origin main
echo Done.
pause
