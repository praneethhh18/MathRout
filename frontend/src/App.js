import React, { useState, useEffect } from 'react';
import { Container, Typography, TextField, Button, Paper, Box, Rating, CircularProgress, Divider } from '@mui/material';
import axios from 'axios';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [question, setQuestion] = useState('');
  const [solution, setSolution] = useState('');
  const [loading, setLoading] = useState(false);
  const [source, setSource] = useState('');
  const [feedback, setFeedback] = useState('');
  const [rating, setRating] = useState(0);
  const [refinedSolution, setRefinedSolution] = useState('');
  const [sampleQuestions, setSampleQuestions] = useState([]);
  const [loadingSamples, setLoadingSamples] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchSampleQuestions();
  }, []);

  const fetchSampleQuestions = async () => {
    setLoadingSamples(true);
    try {
      const response = await axios.get(`${API_URL}/api/sample-questions`);
      setSampleQuestions(response.data.sample_questions);
    } catch (err) {
      console.error('Error fetching sample questions:', err);
      setError('Failed to load sample questions');
    } finally {
      setLoadingSamples(false);
    }
  };

  const handleQuestionSubmit = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;

    setLoading(true);
    setError('');
    setSolution('');
    setSource('');
    setRefinedSolution('');

    try {
      const response = await axios.post(`${API_URL}/api/ask`, { question });
      setSolution(response.data.solution);
      setSource(response.data.source);
    } catch (err) {
      console.error('Error asking question:', err);
      setError(err.response?.data?.detail || 'An error occurred while processing your question');
    } finally {
      setLoading(false);
    }
  };

  const handleFeedbackSubmit = async () => {
    if (!feedback.trim() || rating === 0) {
      setError('Please provide both feedback and rating');
      return;
    }

    setLoading(true);
    setError('');

    try {
      // First store the feedback
      await axios.post(`${API_URL}/api/feedback`, {
        question,
        original_solution: solution,
        feedback,
        rating
      });

      // Then get a refined solution
      const refineResponse = await axios.post(`${API_URL}/api/refine`, {
        question,
        original_solution: solution,
        feedback
      });

      setRefinedSolution(refineResponse.data.refined_solution);
    } catch (err) {
      console.error('Error submitting feedback:', err);
      setError('Failed to process feedback');
    } finally {
      setLoading(false);
    }
  };

  const handleSampleQuestionClick = (sampleQuestion) => {
    setQuestion(sampleQuestion.question);
  };

  return (
    <Container maxWidth="md">
      <Typography variant="h3" component="h1" gutterBottom align="center" sx={{ my: 4 }}>
        Math Routing Agent
      </Typography>

      <Paper elevation={3} sx={{ p: 3, mb: 4 }}>
        <Typography variant="h5" component="h2" gutterBottom>
          Ask a Math Question
        </Typography>
        <form onSubmit={handleQuestionSubmit}>
          <TextField
            label="Your math question"
            variant="outlined"
            fullWidth
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            sx={{ mb: 2 }}
          />
          <Button 
            type="submit" 
            variant="contained" 
            color="primary" 
            disabled={loading || !question.trim()}
          >
            {loading ? <CircularProgress size={24} /> : 'Get Solution'}
          </Button>
        </form>
      </Paper>

      {loadingSamples ? (
        <CircularProgress size={24} sx={{ display: 'block', mx: 'auto' }} />
      ) : (
        <Paper elevation={3} sx={{ p: 3, mb: 4 }}>
          <Typography variant="h6" gutterBottom>
            Sample Questions
          </Typography>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
            {sampleQuestions.map((q, index) => (
              <Button 
                key={index} 
                variant="outlined" 
                onClick={() => handleSampleQuestionClick(q)}
                sx={{ justifyContent: 'flex-start', textTransform: 'none' }}
              >
                {q.question}
              </Button>
            ))}
          </Box>
        </Paper>
      )}

      {error && (
        <Paper elevation={3} sx={{ p: 3, mb: 4, bgcolor: '#ffebee' }}>
          <Typography color="error">{error}</Typography>
        </Paper>
      )}

      {solution && (
        <Paper elevation={3} sx={{ p: 3, mb: 4 }}>
          <Typography variant="h5" component="h2" gutterBottom>
            Solution
          </Typography>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Source: {source}
          </Typography>
          <Typography variant="body1" component="div" sx={{ whiteSpace: 'pre-line', mb: 4 }}>
            {solution}
          </Typography>

          <Divider sx={{ my: 3 }} />

          <Typography variant="h6" gutterBottom>
            Provide Feedback
          </Typography>
          <Box sx={{ mb: 2 }}>
            <Typography component="legend">Rate this solution:</Typography>
            <Rating
              name="solution-rating"
              value={rating}
              onChange={(event, newValue) => {
                setRating(newValue);
              }}
            />
          </Box>
          <TextField
            label="Your feedback"
            variant="outlined"
            fullWidth
            multiline
            rows={3}
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            sx={{ mb: 2 }}
          />
          <Button 
            variant="contained" 
            color="secondary" 
            onClick={handleFeedbackSubmit}
            disabled={loading || !feedback.trim() || rating === 0}
          >
            {loading ? <CircularProgress size={24} /> : 'Submit Feedback'}
          </Button>
        </Paper>
      )}

      {refinedSolution && (
        <Paper elevation={3} sx={{ p: 3, mb: 4 }}>
          <Typography variant="h5" component="h2" gutterBottom>
            Refined Solution
          </Typography>
          <Typography variant="body1" component="div" sx={{ whiteSpace: 'pre-line' }}>
            {refinedSolution}
          </Typography>
        </Paper>
      )}
    </Container>
  );
}

export default App;