import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';
import { Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const Results = () => {
  const { sessionId } = useParams();
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchAnalysis();
  }, [sessionId]);

  const fetchAnalysis = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`http://localhost:8000/api/v1/analysis/interview/${sessionId}`);
      setAnalysis(response.data);
    } catch (error) {
      setError('Analysis not found. Please complete the interview first.');
      console.error('Error fetching analysis:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto py-12 px-4">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading analysis results...</p>
        </div>
      </div>
    );
  }

  if (error || !analysis) {
    return (
      <div className="max-w-4xl mx-auto py-12 px-4">
        <div className="bg-white shadow rounded-lg p-8 text-center">
          <div className="text-red-500 text-6xl mb-4">⚠️</div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Analysis Not Available</h2>
          <p className="text-gray-600 mb-6">{error || 'No analysis data found for this session.'}</p>
          <button
            onClick={() => window.history.back()}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Go Back
          </button>
        </div>
      </div>
    );
  }

  // Prepare chart data
  const chartData = {
    labels: ['Speech Fluency', 'Filler Words', 'Pauses', 'Eye Contact', 'Face Stability', 'Smiling'],
    datasets: [
      {
        label: 'Confidence Metrics',
        data: [
          Math.min(100, Math.max(0, analysis.words_per_minute >= 120 && analysis.words_per_minute <= 160 ? 100 : 100 - Math.abs(analysis.words_per_minute - 140) * 2)),
          Math.min(100, Math.max(0, 100 - analysis.filler_word_rate * 10)),
          Math.min(100, Math.max(0, 100 - analysis.long_pause_count * 10)),
          analysis.eye_contact_score,
          analysis.face_orientation_stability,
          Math.min(100, Math.max(0, analysis.smile_frequency >= 0.5 && analysis.smile_frequency <= 2.0 ? 100 : 70))
        ],
        backgroundColor: [
          'rgba(54, 162, 235, 0.6)',
          'rgba(255, 99, 132, 0.6)',
          'rgba(255, 205, 86, 0.6)',
          'rgba(75, 192, 192, 0.6)',
          'rgba(153, 102, 255, 0.6)',
          'rgba(255, 159, 64, 0.6)'
        ],
        borderColor: [
          'rgba(54, 162, 235, 1)',
          'rgba(255, 99, 132, 1)',
          'rgba(255, 205, 86, 1)',
          'rgba(75, 192, 192, 1)',
          'rgba(153, 102, 255, 1)',
          'rgba(255, 159, 64, 1)'
        ],
        borderWidth: 1,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Confidence Metrics Breakdown',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
      },
    },
  };

  return (
    <div className="max-w-6xl mx-auto py-8 px-4">
      {/* Header */}
      <div className="bg-white shadow rounded-lg p-6 mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Interview Analysis Results</h1>
            <p className="text-gray-600 mt-2">Session ID: {sessionId}</p>
          </div>
          <div className="text-center">
            <div className="text-5xl font-bold text-blue-600">
              {analysis.overall_confidence}%
            </div>
            <div className="text-gray-600">Overall Confidence Score</div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Main Metrics */}
        <div className="lg:col-span-2 space-y-8">
          {/* Detailed Metrics */}
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-6">Detailed Metrics</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="font-medium text-gray-900 mb-2">Speech Analysis</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Words per minute:</span>
                    <span className="font-medium">{analysis.words_per_minute}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Total words:</span>
                    <span className="font-medium">{analysis.total_words}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Filler words:</span>
                    <span className="font-medium">{analysis.filler_word_count}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Filler rate:</span>
                    <span className="font-medium">{analysis.filler_word_rate}/min</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Long pauses:</span>
                    <span className="font-medium">{analysis.long_pause_count}</span>
                  </div>
                </div>
              </div>

              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="font-medium text-gray-900 mb-2">Facial Analysis</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Eye contact:</span>
                    <span className="font-medium">{analysis.eye_contact_score}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Face stability:</span>
                    <span className="font-medium">{analysis.face_orientation_stability}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Smile frequency:</span>
                    <span className="font-medium">{analysis.smile_frequency}/min</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Head movement:</span>
                    <span className="font-medium">{analysis.head_movement_variance}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Chart */}
          <div className="bg-white shadow rounded-lg p-6">
            <Bar data={chartData} options={chartOptions} />
          </div>

          {/* Transcript */}
          {analysis.raw_transcript && (
            <div className="bg-white shadow rounded-lg p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Transcript</h2>
              <div className="bg-gray-50 rounded-lg p-4 max-h-60 overflow-y-auto">
                <p className="text-gray-700 whitespace-pre-line">{analysis.raw_transcript}</p>
              </div>
            </div>
          )}
        </div>

        {/* Recommendations */}
        <div className="space-y-8">
          {/* Strengths */}
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Strengths</h2>
            <div className="space-y-3">
              {analysis.json_feedback && JSON.parse(analysis.json_feedback).strengths?.map((strength, index) => (
                <div key={index} className="flex items-start">
                  <div className="flex-shrink-0 mt-1">
                    <svg className="h-5 w-5 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                  </div>
                  <p className="ml-3 text-gray-700">{strength}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Areas for Improvement */}
          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Areas for Improvement</h2>
            <div className="space-y-3">
              {analysis.json_feedback && JSON.parse(analysis.json_feedback).areas_for_improvement?.map((improvement, index) => (
                <div key={index} className="flex items-start">
                  <div className="flex-shrink-0 mt-1">
                    <svg className="h-5 w-5 text-yellow-500" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                    </svg>
                  </div>
                  <p className="ml-3 text-gray-700">{improvement}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Overall Assessment */}
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
            <h2 className="text-xl font-bold text-blue-900 mb-3">Overall Assessment</h2>
            <p className="text-blue-800">
              {analysis.json_feedback && JSON.parse(analysis.json_feedback).overall_assessment}
            </p>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="mt-8 flex justify-center space-x-4">
        <button
          onClick={() => window.print()}
          className="px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700"
        >
          Print Results
        </button>
        <button
          onClick={() => window.history.back()}
          className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          New Interview
        </button>
      </div>
    </div>
  );
};

export default Results;