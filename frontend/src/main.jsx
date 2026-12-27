import React from 'react';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import './styles/app.css';
import './styles/editorial-interface.css';
import './styles/soft-system-interface.css';

createRoot(document.getElementById('root')).render(<App />);
