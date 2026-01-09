# 🚀 Deployment Guide

Complete guide for deploying the Student Placement Predictor application.

---

## 📋 Pre-Deployment Checklist

- [ ] All Python files are present and error-free
- [ ] `requirements.txt` is up to date
- [ ] Dataset (`placementdata.csv`) is included
- [ ] Models are trained (or will be trained on first run)
- [ ] `.gitignore` is properly configured
- [ ] README.md is complete

---

## 🌐 Deployment Options

### Option 1: Streamlit Cloud (Recommended - Free)

**Advantages:**
- ✅ Free hosting
- ✅ Easy deployment from GitHub
- ✅ Automatic updates on git push
- ✅ HTTPS enabled by default
- ✅ No server management needed

**Steps:**

1. **Prepare Your Repository**
   ```bash
   # Ensure you're in the project directory
   cd student_placement-predictor

   # Initialize git (if not already done)
   git init

   # Add all files
   git add .

   # Commit
   git commit -m "Initial commit - Student Placement Predictor"

   # Create GitHub repository and push
   git remote add origin https://github.com/yourusername/student_placement-predictor.git
   git branch -M main
   git push -u origin main
   ```

2. **Train Models Locally First**
   ```bash
   # Install dependencies
   pip install -r requirements.txt

   # Train models
   python model_training.py

   # Commit trained models
   git add models/
   git commit -m "Add trained models"
   git push
   ```

3. **Deploy on Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select your repository: `yourusername/student_placement-predictor`
   - Branch: `main`
   - Main file path: `app.py`
   - Click "Deploy"

4. **Wait for Deployment**
   - Streamlit will install dependencies from `requirements.txt`
   - Your app will be live at: `https://yourusername-student-placement-predictor.streamlit.app`

**Configuration:**
- The `.streamlit/config.toml` file will be automatically applied
- No additional configuration needed

---

### Option 2: Heroku

**Steps:**

1. **Install Heroku CLI**
   ```bash
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Create Heroku Files**

   Create `Procfile`:
   ```
   web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
   ```

   Create `setup.sh`:
   ```bash
   mkdir -p ~/.streamlit/

   echo "\
   [server]\n\
   headless = true\n\
   port = $PORT\n\
   enableCORS = false\n\
   \n\
   " > ~/.streamlit/config.toml
   ```

3. **Deploy**
   ```bash
   heroku login
   heroku create your-app-name
   git push heroku main
   ```

---

### Option 3: AWS EC2

**Steps:**

1. **Launch EC2 Instance**
   - AMI: Ubuntu Server 22.04 LTS
   - Instance Type: t2.medium (minimum)
   - Security Group: Open ports 22 (SSH) and 8501 (Streamlit)

2. **Connect and Setup**
   ```bash
   # SSH into instance
   ssh -i your-key.pem ubuntu@your-instance-ip

   # Update system
   sudo apt update && sudo apt upgrade -y

   # Install Python and pip
   sudo apt install python3 python3-pip -y

   # Clone repository
   git clone https://github.com/yourusername/student_placement-predictor.git
   cd student_placement-predictor

   # Install dependencies
   pip3 install -r requirements.txt

   # Train models
   python3 model_training.py

   # Run Streamlit
   streamlit run app.py --server.port=8501 --server.address=0.0.0.0
   ```

3. **Keep Running (Using tmux or screen)**
   ```bash
   # Install tmux
   sudo apt install tmux -y

   # Start tmux session
   tmux new -s streamlit

   # Run app
   streamlit run app.py --server.port=8501 --server.address=0.0.0.0

   # Detach: Ctrl+B then D
   # Reattach: tmux attach -t streamlit
   ```

---

### Option 4: Docker Container

**Steps:**

1. **Create Dockerfile**
   ```dockerfile
   FROM python:3.9-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY . .

   EXPOSE 8501

   CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
   ```

2. **Build and Run**
   ```bash
   # Build image
   docker build -t placement-predictor .

   # Run container
   docker run -p 8501:8501 placement-predictor
   ```

3. **Deploy to Docker Hub**
   ```bash
   docker tag placement-predictor yourusername/placement-predictor
   docker push yourusername/placement-predictor
   ```

---

## 🔧 Environment Configuration

### Environment Variables (if needed)

Create `.streamlit/secrets.toml` for sensitive data:
```toml
# API keys, database credentials, etc.
[database]
host = "your-db-host"
port = 5432
```

**Note:** Don't commit this file to git (already in `.gitignore`)

---

## 📊 Model Training on Deployment

### Pre-trained Models (Recommended)

Train models locally and commit to repository:
```bash
python model_training.py
git add models/
git commit -m "Add pre-trained models"
git push
```

### Train on First Run

If models are too large for git:
1. Add `models/` to `.gitignore`
2. Modify `app.py` to auto-train on first run
3. Use Streamlit Cloud secrets to store model URLs
4. Download models from cloud storage on startup

---

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError"
**Solution:** Ensure all dependencies are in `requirements.txt`

### Issue: "Memory Limit Exceeded"
**Solution:**
- Use lighter models (exclude XGBoost if needed)
- Reduce dataset size for demo
- Upgrade to paid tier

### Issue: "Models not loading"
**Solution:**
- Check if `models/` directory exists
- Verify model files are committed to git
- Check file permissions

### Issue: "Slow performance"
**Solution:**
- Enable caching with `@st.cache_data`
- Load models only once
- Optimize data loading

---

## 📈 Post-Deployment

### Monitoring
- Check Streamlit Cloud metrics
- Monitor app usage and performance
- Review error logs

### Updates
```bash
# Make changes locally
git add .
git commit -m "Update: description"
git push

# Streamlit Cloud auto-deploys on push
```

### Custom Domain
- Streamlit Cloud: Upgrade to paid plan
- Other platforms: Configure DNS settings

---

## 💰 Cost Estimation

### Free Tier Options
- **Streamlit Cloud:** Free (1 app, public)
- **Heroku:** Free tier discontinued
- **AWS Free Tier:** 12 months (limited hours)

### Paid Options
- **Streamlit Cloud Pro:** $20/month
- **AWS EC2 t2.medium:** ~$35/month
- **Digital Ocean:** $6-12/month

---

## 🔒 Security Considerations

1. **Don't commit sensitive data**
   - Use `.gitignore` for secrets
   - Use environment variables

2. **Input validation**
   - Already implemented in app

3. **Rate limiting**
   - Consider adding for production

4. **HTTPS**
   - Automatic on Streamlit Cloud
   - Configure for other platforms

---

## 📞 Support

For deployment issues:
1. Check Streamlit docs: https://docs.streamlit.io/
2. Community forum: https://discuss.streamlit.io/
3. GitHub issues: Create an issue in your repository

---

**Happy Deploying! 🚀**
