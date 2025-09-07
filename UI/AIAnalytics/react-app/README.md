# AI Analytics Dashboard - React.js

A modern, responsive React.js application for AI-powered booking analytics, migrated from Streamlit with enhanced UI/UX and latest design practices.

## 🚀 Features

- **Modern React Architecture**: Built with React 18, TypeScript, and Material-UI
- **Responsive Design**: Mobile-first approach with adaptive layouts
- **State Management**: Redux Toolkit for predictable state management
- **Data Visualization**: Recharts and MUI X Charts for interactive charts
- **File Upload**: Drag-and-drop CSV file upload with progress tracking
- **Real-time Updates**: React Query for efficient data fetching and caching
- **Theme Support**: Light/Dark theme toggle with Material-UI theming
- **Error Handling**: Comprehensive error boundaries and user feedback
- **Accessibility**: WCAG compliant with keyboard navigation support

## 🛠️ Tech Stack

- **Frontend**: React 18, TypeScript, Material-UI v5
- **State Management**: Redux Toolkit, React Query
- **Routing**: React Router v6
- **Charts**: Recharts, MUI X Charts
- **File Handling**: React Dropzone
- **Date Handling**: date-fns
- **HTTP Client**: Axios
- **Build Tool**: Create React App

## 📦 Installation

1. **Prerequisites**
   ```bash
   node >= 16.0.0
   npm >= 8.0.0
   ```

2. **Install Dependencies**
   ```bash
   cd react-app
   npm install
   ```

3. **Environment Setup**
   ```bash
   cp .env.example .env.local
   ```
   Update the environment variables in `.env.local`:
   ```
   REACT_APP_API_URL=http://127.0.0.1:5000/api
   REACT_APP_VERSION=1.0.0
   ```

4. **Start Development Server**
   ```bash
   npm start
   ```
   The application will open at `http://localhost:3000`

## 🏗️ Project Structure

```
react-app/
├── public/                 # Static assets
├── src/
│   ├── components/         # Reusable UI components
│   │   ├── Dashboard/      # Dashboard-specific components
│   │   ├── Layout/         # Layout components (Header, Sidebar)
│   │   ├── Upload/         # File upload components
│   │   └── ...
│   ├── pages/             # Page components
│   │   ├── Dashboard/
│   │   ├── UploadData/
│   │   └── ...
│   ├── services/          # API services
│   ├── store/             # Redux store and slices
│   ├── types/             # TypeScript type definitions
│   ├── theme/             # Material-UI theme configuration
│   ├── hooks/             # Custom React hooks
│   └── utils/             # Utility functions
├── package.json
├── tsconfig.json
└── README.md
```

## 🎨 Design System

### Color Palette
- **Primary**: #667eea (Blue gradient)
- **Secondary**: #764ba2 (Purple gradient)
- **Success**: #4caf50 (Green)
- **Warning**: #ff9800 (Orange)
- **Error**: #f44336 (Red)
- **Info**: #2196f3 (Blue)

### Typography
- **Font Family**: Roboto
- **Headings**: 600 weight
- **Body**: 400 weight
- **Buttons**: 500 weight, no text transform

### Components
- **Cards**: 12px border radius, subtle shadows
- **Buttons**: 8px border radius, gradient backgrounds
- **Inputs**: 8px border radius, consistent styling
- **Charts**: Responsive, interactive, accessible

## 🔧 Available Scripts

- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests
- `npm run lint` - Run ESLint
- `npm run lint:fix` - Fix ESLint issues
- `npm run type-check` - Run TypeScript type checking

## 📱 Responsive Breakpoints

- **xs**: 0px - 600px (Mobile)
- **sm**: 600px - 900px (Tablet)
- **md**: 900px - 1200px (Desktop)
- **lg**: 1200px+ (Large Desktop)

## 🔌 API Integration

The application integrates with the existing Python backend API:

- **Base URL**: `http://127.0.0.1:5000/api`
- **Authentication**: Bearer token (configurable)
- **Endpoints**:
  - `GET /dashboard` - Dashboard data
  - `POST /upload` - File upload
  - `GET /patterns` - Booking patterns
  - `GET /analysis` - Customer analysis
  - `GET /recommendations` - AI recommendations

## 🚀 Deployment

### Production Build
```bash
npm run build
```

### Environment Variables
```bash
REACT_APP_API_URL=https://your-api-domain.com/api
REACT_APP_VERSION=1.0.0
```

### Docker (Optional)
```dockerfile
FROM node:16-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## 🧪 Testing

```bash
# Run all tests
npm test

# Run tests in watch mode
npm test -- --watch

# Run tests with coverage
npm test -- --coverage
```

## 📈 Performance

- **Code Splitting**: Automatic route-based code splitting
- **Lazy Loading**: Components loaded on demand
- **Memoization**: React.memo and useMemo for optimization
- **Bundle Analysis**: Use `npm run build` and analyze the build folder

## 🔒 Security

- **XSS Protection**: React's built-in XSS protection
- **CSRF Protection**: Axios CSRF token handling
- **Input Validation**: Form validation with react-hook-form
- **Secure Headers**: Content Security Policy ready

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the code comments

## 🔄 Migration Notes

This React application maintains full feature parity with the original Streamlit application:

- ✅ All pages migrated
- ✅ File upload functionality
- ✅ Dashboard with charts and KPIs
- ✅ Responsive design
- ✅ Error handling
- ✅ API integration
- ✅ Modern UI/UX improvements

The migration provides:
- Better performance
- Improved user experience
- Mobile responsiveness
- Modern development practices
- Enhanced maintainability
