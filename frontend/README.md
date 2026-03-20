# Sentinel-AI Dashboard

The frontend for the Sentinel-AI project, designed as a futuristic, enterprise-grade security monitor.

## 🚀 Features

- **Modern Architecture**: Built with React 19, Vite, and TailwindCSS v4.
- **Immersive Design**: Uses "Glassmorphism" (blur effects), gradients, and deep dark themes suitable for SOC (Security Operations Center) environments.
- **Advanced Animations**: 
  - **Framer Motion**: Smooth entry transitions, hover effects, and layout shifts.
  - **AI Visualization**: Custom CSS/SVG animations in the `AIAgentPanel` simulating real-time log scanning.
- **Real-Time Updates**: Polls the backend every 3 seconds for new threats (configurable).

## 📂 Project Structure

```
src/
├── components/
│   ├── AIAgentPanel.jsx   # The visual core of the AI, showing scanning states
│   ├── Timeline.jsx       # Vertical list of recent security events
│   └── TopNav.jsx         # Main navigation bar with user profile and search
├── Dashboard.jsx          # Main grid layout assembling all widgets
├── App.jsx                # Router setup
├── api.js                 # API adapters for fetching alerts
└── index.css              # Global styles and Tailwind directives
```

## 🛠️ Setup & Running

1. **Install Dependencies**:
   ```bash
   npm install
   ```
   *Dependencies include `framer-motion`, `lucide-react`, `lottie-react`, and `tailwindcss`.*

2. **Run Development Server**:
   ```bash
   npm run dev
   ```
   Access the dashboard at `http://localhost:5173`.

3. **Build for Production**:
   ```bash
   npm run build
   ```

## 🎨 Design System

- **Color Palette**:
  - **Background**: Slate-950 (`#0b1120`)
  - **Accents**: 
    - Critical: Rose-500
    - High: Orange-500
    - Success/Safe: Emerald-500
    - Info/AI: Blue-600 & Indigo-600
- **Typography**: Inter (Google Fonts)
