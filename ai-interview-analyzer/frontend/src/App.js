import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Home from './pages/Home';
import Interview from './pages/Interview';
import Results from './pages/Results';

function App() {
  const [currentSession, setCurrentSession] = useState(null);

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <header className="bg-white shadow">
          <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
            <h1 className="text-3xl font-bold text-gray-900">
              AI Interview Readiness Analyzer
            </h1>
          </div>
        </header>
        <main>
          <Routes>
            <Route path="/" element={<Home setCurrentSession={setCurrentSession} />} />
            <Route path="/interview" element={<Interview currentSession={currentSession} />} />
            <Route path="/results/:sessionId" element={<Results />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;