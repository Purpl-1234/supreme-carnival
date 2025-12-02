# Deploy to Render (Free)

## Steps to Deploy

1. **Sign up** at [https://render.com](https://render.com) (free account)

2. **Create GitHub repo**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/adventure-game.git
   git branch -M main
   git push -u origin main
   ```

3. **Connect to Render**:
   - Go to https://dashboard.render.com
   - Click "New +"
   - Select "Web Service"
   - Connect your GitHub repo
   - Select the adventure-game repo
   - Set build command: `pip install -r requirements.txt`
   - Set start command: `python web_server.py`
   - Choose Free plan
   - Click Deploy

4. **Get your link**: Your game will be live at `https://adventure-game-xxx.onrender.com`

## Alternative: Deploy to Railway

1. Sign up at [https://railway.app](https://railway.app)
2. Connect GitHub repo
3. Railway auto-detects Python and deploys
4. Get your public URL instantly

## Alternative: Deploy to Heroku (Paid, but flexible)

1. Sign up at [https://heroku.com](https://heroku.com)
2. Create new app
3. Connect GitHub
4. Deploy from main branch

## Free Tier Limitations

- **Render/Railway**: Free tier has ~15 min auto-sleep, 512MB RAM
- **Good for**: Sharing with friends, light testing
- **Not suitable**: Heavy production use

All should work fine for this game!

## Troubleshooting

**"Port already in use"**: The server defaults to port 5000. On cloud hosting it uses the PORT env var automatically.

**"Module not found"**: Make sure `requirements.txt` is up to date:
```bash
pip freeze > requirements.txt
```

**Slow startup**: Free tier takes 30-60 seconds to boot. Normal!
