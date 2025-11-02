# Lab Portal Dashboard

A modern React/Next.js dashboard for lab staff to manage microbiome sample processing, reports, and analytics.

## Features

- **Sample Management**: Track and manage sample submissions from customers
- **Report Generation**: View and download microbiome analysis reports  
- **Real-time Analytics**: Dashboard with key metrics and processing statistics
- **Customer & Vendor Management**: View customer and vendor information
- **Notification Center**: Stay updated on sample processing status
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## Tech Stack

- **Frontend**: React 18, Next.js 14, TypeScript
- **Styling**: Tailwind CSS, Headless UI
- **Icons**: Heroicons
- **State Management**: React Hooks
- **API Integration**: Custom fetch-based API client
- **Development**: ESLint, PostCSS

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm or yarn
- Running Lab Portal FastAPI backend

### Installation

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env.local
   ```
   Update `.env.local` with your API endpoint and configuration.

3. **Run development server:**
   ```bash
   npm run dev
   ```

4. **Open your browser:**
   Navigate to [http://localhost:3000](http://localhost:3000)

## Project Structure

```
dashboard/
├── src/
│   ├── components/          # Reusable React components
│   │   └── Layout.tsx       # Main layout component
│   ├── pages/               # Next.js pages
│   │   ├── _app.tsx         # App wrapper
│   │   ├── _document.tsx    # Document structure
│   │   ├── index.tsx        # Home page (redirects to dashboard)
│   │   ├── dashboard.tsx    # Main dashboard page
│   │   ├── samples.tsx      # Sample management page
│   │   └── reports.tsx      # Reports page
│   ├── lib/                 # Utility libraries
│   │   └── api.ts           # API client
│   └── styles/              # Global styles
│       └── globals.css      # Tailwind CSS imports
├── public/                  # Static assets
├── .env.example             # Environment template
├── .env.local               # Local environment (create from template)
├── next.config.js           # Next.js configuration
├── tailwind.config.js       # Tailwind CSS configuration
├── tsconfig.json            # TypeScript configuration
└── package.json             # Dependencies and scripts
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript compiler

## Pages Overview

### Dashboard (`/dashboard`)
- Overview of key metrics and statistics
- Recent sample submissions
- System status indicators
- Quick action buttons

### Sample Management (`/samples`)
- Searchable and filterable sample table
- Status tracking and updates
- Sample details and processing history
- Bulk operations

### Reports (`/reports`)
- Generated microbiome analysis reports
- Download and preview capabilities
- Report generation status
- Analysis summaries and key findings

## API Integration

The dashboard integrates with the Lab Portal FastAPI backend through a custom API client (`src/lib/api.ts`) that provides:

- Type-safe API calls
- Error handling
- Authentication token management
- Request/response standardization

Example API usage:
```typescript
import { apiClient } from '../lib/api'

// Get samples with filters
const { data, success } = await apiClient.getSamples({
  status: 'processing',
  limit: 10
})

// Update sample status
await apiClient.updateSampleStatus(sampleId, 'completed')
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | FastAPI backend URL | `http://localhost:8000` |
| `NEXT_PUBLIC_JWT_SECRET` | JWT secret for authentication | - |
| `NEXT_PUBLIC_ENABLE_ANALYTICS` | Enable analytics features | `true` |
| `NEXT_PUBLIC_ENABLE_NOTIFICATIONS` | Enable notifications | `true` |

### Tailwind CSS Theme

The dashboard uses a custom color palette defined in `tailwind.config.js`:

- **Primary**: Blue tones for main actions and branding
- **Secondary**: Gray tones for text and subtle elements  
- **Success**: Green for completed states
- **Warning**: Yellow for pending/processing states
- **Error**: Red for failed states

## Development Guidelines

### Code Style
- Use TypeScript for all components and utilities
- Follow React best practices and hooks patterns
- Implement proper error boundaries and loading states
- Use semantic HTML and accessibility features

### Component Structure
```typescript
interface ComponentProps {
  // Define all props with types
}

export default function Component({ prop1, prop2 }: ComponentProps) {
  // Component logic
  return (
    // JSX structure
  )
}
```

### API Integration
- Always handle loading and error states
- Use the provided API client for backend communication
- Implement proper data validation and error messages
- Cache frequently accessed data when appropriate

## Deployment

### Production Build
```bash
npm run build
npm start
```

### Docker Deployment
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

### Environment Setup
- Configure `NEXT_PUBLIC_API_URL` to point to production FastAPI backend
- Set up proper authentication tokens and secrets
- Enable production optimizations in Next.js config

## Support

For issues and questions:
1. Check the FastAPI backend is running and accessible
2. Verify environment configuration
3. Check browser console for JavaScript errors
4. Review API response errors in network tab

## License

This project is part of the Lab Portal microservice ecosystem.