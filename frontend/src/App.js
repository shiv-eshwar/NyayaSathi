import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Textarea } from "./components/ui/textarea";
import { Badge } from "./components/ui/badge";
import { Separator } from "./components/ui/separator";
import { ScrollArea } from "./components/ui/scroll-area";
import { AlertCircle, Scale, Search, BookOpen, FileText, Clock } from "lucide-react";
import { Alert, AlertDescription } from "./components/ui/alert";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);

  const handleQuery = async () => {
    if (!query.trim()) return;
    
    setLoading(true);
    try {
      const result = await axios.post(`${API}/query`, {
        query: query,
        language_preference: "en"
      });
      setResponse(result.data);
      fetchHistory(); // Refresh history
    } catch (error) {
      console.error("Error processing query:", error);
      setResponse({
        answer: "Error processing your query. Please try again.",
        quotes: [],
        citations: [],
        disclaimer: "Technical error occurred"
      });
    }
    setLoading(false);
  };

  const fetchHistory = async () => {
    try {
      const result = await axios.get(`${API}/history?limit=5`);
      setHistory(result.data);
    } catch (error) {
      console.error("Error fetching history:", error);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleQuery();
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 via-orange-50 to-red-50">
      {/* Header */}
      <div className="bg-white/80 backdrop-blur-sm border-b border-amber-200 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 py-4">
          <div className="flex items-center gap-3">
            <Scale className="h-8 w-8 text-amber-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">NyayaSathi</h1>
              <p className="text-sm text-gray-600">Nepal Law Research Assistant</p>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto p-4 space-y-6">
        {/* Query Interface */}
        <Card className="border-amber-200 shadow-lg">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Search className="h-5 w-5 text-amber-600" />
              Ask Your Legal Question
            </CardTitle>
            <CardDescription>
              Get grounded answers from Nepal's Constitution, Acts, and Rules with exact citations
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <Textarea
              placeholder="e.g., What documents are required for birth certificate registration?"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              className="min-h-[80px] border-amber-200 focus:border-amber-400"
            />
            <div className="flex gap-2">
              <Button 
                onClick={handleQuery} 
                disabled={loading || !query.trim()}
                className="bg-amber-600 hover:bg-amber-700 text-white"
              >
                {loading ? "Processing..." : "Ask NyayaSathi"}
              </Button>
              <Button 
                variant="outline" 
                onClick={() => setShowHistory(!showHistory)}
                className="border-amber-200 text-amber-700 hover:bg-amber-50"
              >
                <Clock className="h-4 w-4 mr-2" />
                History
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Response Display */}
        {response && (
          <Card className="border-amber-200 shadow-lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-5 w-5 text-amber-600" />
                Legal Answer
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Answer */}
              <div>
                <h3 className="font-semibold text-gray-900 mb-2">Answer</h3>
                <p className="text-gray-700 leading-relaxed">{response.answer}</p>
              </div>

              {/* Quotes */}
              {response.quotes && response.quotes.length > 0 && (
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">Quoted Law</h3>
                  <div className="space-y-3">
                    {response.quotes.map((quote, index) => (
                      <div key={index} className="border-l-4 border-amber-400 pl-4 bg-amber-50 p-3 rounded-r">
                        <p className="text-gray-700 italic">{quote}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Citations */}
              {response.citations && response.citations.length > 0 && (
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">Citations</h3>
                  <div className="space-y-2">
                    {response.citations.map((citation, index) => (
                      <Badge key={index} variant="outline" className="mr-2 mb-2 border-amber-300 text-amber-700">
                        {citation.act_or_rule}, {citation.article_or_section}
                        {citation.gazette_issue_and_date && (
                          <span className="text-xs ml-1">({citation.gazette_issue_and_date})</span>
                        )}
                      </Badge>
                    ))}
                  </div>
                </div>
              )}

              {/* Next Steps */}
              {response.next_steps && (
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">Next Steps</h3>
                  <p className="text-gray-700">{response.next_steps}</p>
                </div>
              )}

              {/* Disclaimer */}
              <Alert className="border-amber-200 bg-amber-50">
                <AlertCircle className="h-4 w-4 text-amber-600" />
                <AlertDescription className="text-amber-800">
                  {response.disclaimer}
                </AlertDescription>
              </Alert>
            </CardContent>
          </Card>
        )}

        {/* History Panel */}
        {showHistory && history.length > 0 && (
          <Card className="border-amber-200 shadow-lg">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BookOpen className="h-5 w-5 text-amber-600" />
                Recent Queries
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-64">
                <div className="space-y-3">
                  {history.map((item, index) => (
                    <div key={index} className="p-3 bg-amber-50 rounded border border-amber-200">
                      <p className="font-medium text-gray-900 mb-1">{item.query}</p>
                      <p className="text-sm text-gray-600 line-clamp-2">{item.response.answer}</p>
                      <p className="text-xs text-gray-500 mt-1">
                        {new Date(item.timestamp).toLocaleString()}
                      </p>
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        )}

        {/* Information Panel */}
        <Card className="border-amber-200 shadow-lg">
          <CardContent className="pt-6">
            <div className="grid md:grid-cols-3 gap-4 text-center">
              <div className="space-y-2">
                <div className="w-12 h-12 bg-amber-100 rounded-full flex items-center justify-center mx-auto">
                  <Scale className="h-6 w-6 text-amber-600" />
                </div>
                <h3 className="font-semibold text-gray-900">Grounded Answers</h3>
                <p className="text-sm text-gray-600">
                  All responses based on Nepal's Constitution, Acts, and Rules
                </p>
              </div>
              <div className="space-y-2">
                <div className="w-12 h-12 bg-amber-100 rounded-full flex items-center justify-center mx-auto">
                  <FileText className="h-6 w-6 text-amber-600" />
                </div>
                <h3 className="font-semibold text-gray-900">Exact Citations</h3>
                <p className="text-sm text-gray-600">
                  Precise section and article references for verification
                </p>
              </div>
              <div className="space-y-2">
                <div className="w-12 h-12 bg-amber-100 rounded-full flex items-center justify-center mx-auto">
                  <AlertCircle className="h-6 w-6 text-amber-600" />
                </div>
                <h3 className="font-semibold text-gray-900">Information Only</h3>
                <p className="text-sm text-gray-600">
                  Educational purposes, not legal advice
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default App;