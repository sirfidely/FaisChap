import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import Rootmap from './Rootmap.jsx';
import './style.css';
import './rootmap.css';

createRoot(document.getElementById('root')).render(<StrictMode><Rootmap /></StrictMode>);
