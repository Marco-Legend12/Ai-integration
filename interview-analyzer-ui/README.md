# AI Interview Analyzer UI

Clean, minimal React interface for AI Interview Readiness Analyzer.

## Features

- **Video Upload**: Drag & drop or click to upload interview videos
- **Real-time Analysis**: Live progress indicator during processing
- **Key Metrics Display**: 
  - Overall confidence score
  - Speech speed (WPM)
  - Filler word percentage
  - Long pause count
  - Eye contact percentage
- **Improvement Suggestions**: Personalized recommendations
- **Responsive Design**: Works on desktop and mobile

## Quick Start

1. **Install dependencies**:
```bash
npm install
```

2. **Start development server**:
```bash
npm start
```

3. **Access the application**:
Open http://localhost:3000 in your browser

## API Integration

The UI expects the backend API to be running at `http://localhost:8000`. 

**Required endpoints**:
- `POST /api/v1/upload` - Video upload and analysis
- `GET /api/v1/result/{session_id}` - Analysis results

## Design Principles

- **Minimal**: Clean interface without unnecessary elements
- **Functional**: Focus on core analysis features
- **Accessible**: Clear visual hierarchy and feedback
- **Responsive**: Works across device sizes
- **Fast**: Optimized loading and interactions

## File Structure

```
src/
├── App.js          # Main application component
├── index.js        # Entry point
└── index.css       # Global styles
```

## Customization

To modify the API endpoint:
```javascript
// In src/App.js
const API_BASE_URL = 'your-api-url';
```

To customize styling:
- Modify CSS variables in `index.css`
- Adjust color scheme and spacing
- Modify responsive breakpoints

## Production Build

```bash
npm run build
```

The build will be output to the `build/` folder, ready for deployment.