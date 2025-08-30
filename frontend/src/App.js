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
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "./components/ui/dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./components/ui/select";
import { AlertCircle, Scale, Search, BookOpen, FileText, Clock, Upload, Database, BarChart3, Settings, Plus, Filter } from "lucide-react";
import { Alert, AlertDescription } from "./components/ui/alert";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);
  const [activeTab, setActiveTab] = useState("query");
  
  // Document management states
  const [documents, setDocuments] = useState([]);
  const [domains, setDomains] = useState([]);
  const [documentTypes, setDocumentTypes] = useState([]);
  const [statistics, setStatistics] = useState(null);
  const [filters, setFilters] = useState({
    domain: "",
    documentType: "",
    status: ""
  });
  
  // New document form states
  const [newDocument, setNewDocument] = useState({
    source_title: "",
    act_or_rule: "",
    article_or_section: "",
    gazette_issue_and_date: "",
    language: "en",
    text_snippet: "",
    url: "",
    tags: "",
    legal_domain: "",
    document_type: "",
    effective_date: "",
    status: "active"
  });
  const [showAddDialog, setShowAddDialog] = useState(false);
  const [bulkImportFile, setBulkImportFile] = useState(null);

  const handleQuery = async () => {
    if (!query.trim()) return;
    
    setLoading(true);
    try {
      const result = await axios.post(`${API}/query`, {
        query: query,
        language_preference: "en",
        domain_filter: filters.domain || null,
        document_type_filter: filters.documentType || null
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

  const fetchDocuments = async () => {
    try {
      const params = new URLSearchParams();
      if (filters.domain) params.append("domain", filters.domain);
      if (filters.documentType) params.append("document_type", filters.documentType);
      if (filters.status) params.append("status", filters.status);
      params.append("limit", "50");
      
      const result = await axios.get(`${API}/legal-documents?${params}`);
      setDocuments(result.data);
    } catch (error) {
      console.error("Error fetching documents:", error);
    }
  };

  const fetchDomains = async () => {
    try {
      const result = await axios.get(`${API}/domains`);
      setDomains(result.data.domains);
    } catch (error) {
      console.error("Error fetching domains:", error);
    }
  };

  const fetchDocumentTypes = async () => {
    try {
      const result = await axios.get(`${API}/document-types`);
      setDocumentTypes(result.data.document_types);
    } catch (error) {
      console.error("Error fetching document types:", error);
    }
  };

  const fetchStatistics = async () => {
    try {
      const result = await axios.get(`${API}/statistics`);
      setStatistics(result.data);
    } catch (error) {
      console.error("Error fetching statistics:", error);
    }
  };

  const handleAddDocument = async () => {
    try {
      const documentData = {
        ...newDocument,
        tags: newDocument.tags.split(',').map(tag => tag.trim()).filter(tag => tag)
      };
      
      await axios.post(`${API}/legal-documents`, documentData);
      
      // Reset form and refresh data
      setNewDocument({
        source_title: "",
        act_or_rule: "",
        article_or_section: "",
        gazette_issue_and_date: "",
        language: "en",
        text_snippet: "",
        url: "",
        tags: "",
        legal_domain: "",
        document_type: "",
        effective_date: "",
        status: "active"
      });
      setShowAddDialog(false);
      fetchDocuments();
      fetchStatistics();
      
    } catch (error) {
      console.error("Error adding document:", error);
      alert("Error adding document. Please check all required fields.");
    }
  };

  const handleBulkImport = async () => {
    if (!bulkImportFile) return;
    
    try {
      const formData = new FormData();
      formData.append("file", bulkImportFile);
      
      const result = await axios.post(`${API}/legal-documents/bulk-import`, formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      
      alert(`Import completed: ${result.data.imported_successfully} documents imported successfully. ${result.data.errors.length} errors.`);
      setBulkImportFile(null);
      fetchDocuments();
      fetchStatistics();
      
    } catch (error) {
      console.error("Error importing documents:", error);
      alert("Error importing documents. Please check file format.");
    }
  };

  const downloadTemplate = async () => {
    try {
      const result = await axios.get(`${API}/legal-documents/template`);
      const template = result.data.template;
      
      // Create CSV template
      const csvContent = [
        Object.keys(template).join(','),
        Object.values(template).map(val => 
          Array.isArray(val) ? val.join(';') : val
        ).join(',')
      ].join('\n');
      
      const blob = new Blob([csvContent], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = 'nepal-legal-document-template.csv';
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      
    } catch (error) {
      console.error("Error downloading template:", error);
    }
  };

  useEffect(() => {
    fetchHistory();
    fetchDomains();
    fetchDocumentTypes();
    fetchStatistics();
  }, []);

  useEffect(() => {
    if (activeTab === "documents") {
      fetchDocuments();
    }
  }, [activeTab, filters]);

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
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Scale className="h-8 w-8 text-amber-600" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">NyayaSathi</h1>
                <p className="text-sm text-gray-600">Nepal Law Research & Management System</p>
              </div>
            </div>
            
            <Tabs value={activeTab} onValueChange={setActiveTab} className="w-auto">
              <TabsList className="bg-amber-100 border-amber-200">
                <TabsTrigger value="query" className="data-[state=active]:bg-amber-600 data-[state=active]:text-white">
                  <Search className="h-4 w-4 mr-2" />
                  Query
                </TabsTrigger>
                <TabsTrigger value="documents" className="data-[state=active]:bg-amber-600 data-[state=active]:text-white">
                  <Database className="h-4 w-4 mr-2" />
                  Documents
                </TabsTrigger>
                <TabsTrigger value="statistics" className="data-[state=active]:bg-amber-600 data-[state=active]:text-white">
                  <BarChart3 className="h-4 w-4 mr-2" />
                  Statistics
                </TabsTrigger>
              </TabsList>
            </Tabs>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto p-4">
        <TabsContent value="query" className="space-y-6">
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
              {/* Filters */}
              <div className="flex gap-2 flex-wrap">
                <Select value={filters.domain} onValueChange={(value) => setFilters({...filters, domain: value})}>
                  <SelectTrigger className="w-48 border-amber-200">
                    <SelectValue placeholder="Filter by Legal Domain" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Domains</SelectItem>
                    {domains.map(domain => (
                      <SelectItem key={domain} value={domain}>{domain}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                
                <Select value={filters.documentType} onValueChange={(value) => setFilters({...filters, documentType: value})}>
                  <SelectTrigger className="w-48 border-amber-200">
                    <SelectValue placeholder="Filter by Document Type" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">All Types</SelectItem>
                    {documentTypes.map(type => (
                      <SelectItem key={type} value={type}>{type}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                
                {(filters.domain || filters.documentType) && (
                  <Button 
                    variant="outline" 
                    onClick={() => setFilters({domain: "", documentType: "", status: ""})}
                    className="border-amber-200 text-amber-700 hover:bg-amber-50"
                  >
                    Clear Filters
                  </Button>
                )}
              </div>
              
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
            <Card className="border-amber-200 shadow-lg response-card">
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
                        <div key={index} className="border-l-4 border-amber-400 pl-4 bg-amber-50 p-3 rounded-r legal-quote">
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
                        <Badge key={index} variant="outline" className="mr-2 mb-2 border-amber-300 text-amber-700 citation-badge">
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
        </TabsContent>

        <TabsContent value="documents" className="space-y-6">
          {/* Document Management Controls */}
          <div className="flex flex-wrap gap-4 items-center justify-between">
            <div className="flex gap-2 flex-wrap">
              {/* Filters */}
              <Select value={filters.domain} onValueChange={(value) => setFilters({...filters, domain: value})}>
                <SelectTrigger className="w-48 border-amber-200">
                  <SelectValue placeholder="Filter by Domain" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="">All Domains</SelectItem>
                  {domains.map(domain => (
                    <SelectItem key={domain} value={domain}>{domain}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
              
              <Select value={filters.documentType} onValueChange={(value) => setFilters({...filters, documentType: value})}>
                <SelectTrigger className="w-48 border-amber-200">
                  <SelectValue placeholder="Filter by Type" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="">All Types</SelectItem>
                  {documentTypes.map(type => (
                    <SelectItem key={type} value={type}>{type}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
              
              <Select value={filters.status} onValueChange={(value) => setFilters({...filters, status: value})}>
                <SelectTrigger className="w-48 border-amber-200">
                  <SelectValue placeholder="Filter by Status" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="">All Status</SelectItem>
                  <SelectItem value="active">Active</SelectItem>
                  <SelectItem value="repealed">Repealed</SelectItem>
                  <SelectItem value="amended">Amended</SelectItem>
                </SelectContent>
              </Select>
            </div>
            
            <div className="flex gap-2">
              <Button onClick={downloadTemplate} variant="outline" className="border-amber-200 text-amber-700 hover:bg-amber-50">
                <Upload className="h-4 w-4 mr-2" />
                Download Template
              </Button>
              
              <Dialog open={showAddDialog} onOpenChange={setShowAddDialog}>
                <DialogTrigger asChild>
                  <Button className="bg-amber-600 hover:bg-amber-700 text-white">
                    <Plus className="h-4 w-4 mr-2" />
                    Add Document
                  </Button>
                </DialogTrigger>
                <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto">
                  <DialogHeader>
                    <DialogTitle>Add New Legal Document</DialogTitle>
                    <DialogDescription>
                      Add a new legal document to the Nepal law database
                    </DialogDescription>
                  </DialogHeader>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Source Title *</label>
                      <Input
                        value={newDocument.source_title}
                        onChange={(e) => setNewDocument({...newDocument, source_title: e.target.value})}
                        placeholder="e.g., Constitution of Nepal"
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Act or Rule *</label>
                      <Input
                        value={newDocument.act_or_rule}
                        onChange={(e) => setNewDocument({...newDocument, act_or_rule: e.target.value})}
                        placeholder="e.g., Constitution of Nepal 2015"
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Article/Section *</label>
                      <Input
                        value={newDocument.article_or_section}
                        onChange={(e) => setNewDocument({...newDocument, article_or_section: e.target.value})}
                        placeholder="e.g., Article 19"
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Legal Domain *</label>
                      <Select value={newDocument.legal_domain} onValueChange={(value) => setNewDocument({...newDocument, legal_domain: value})}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select domain" />
                        </SelectTrigger>
                        <SelectContent>
                          {domains.map(domain => (
                            <SelectItem key={domain} value={domain}>{domain}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Document Type *</label>
                      <Select value={newDocument.document_type} onValueChange={(value) => setNewDocument({...newDocument, document_type: value})}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select type" />
                        </SelectTrigger>
                        <SelectContent>
                          {documentTypes.map(type => (
                            <SelectItem key={type} value={type}>{type}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="col-span-2 space-y-2">
                      <label className="text-sm font-medium">Text Content *</label>
                      <Textarea
                        value={newDocument.text_snippet}
                        onChange={(e) => setNewDocument({...newDocument, text_snippet: e.target.value})}
                        placeholder="Full text of the legal provision"
                        className="min-h-[100px]"
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Tags</label>
                      <Input
                        value={newDocument.tags}
                        onChange={(e) => setNewDocument({...newDocument, tags: e.target.value})}
                        placeholder="tag1, tag2, tag3"
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">URL</label>
                      <Input
                        value={newDocument.url}
                        onChange={(e) => setNewDocument({...newDocument, url: e.target.value})}
                        placeholder="https://www.lawcommission.gov.np/..."
                      />
                    </div>
                  </div>
                  <div className="flex justify-end gap-2 mt-4">
                    <Button variant="outline" onClick={() => setShowAddDialog(false)}>
                      Cancel
                    </Button>
                    <Button onClick={handleAddDocument} className="bg-amber-600 hover:bg-amber-700 text-white">
                      Add Document
                    </Button>
                  </div>
                </DialogContent>
              </Dialog>
            </div>
          </div>

          {/* Bulk Import Section */}
          <Card className="border-amber-200">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Upload className="h-5 w-5 text-amber-600" />
                Bulk Import Documents
              </CardTitle>
              <CardDescription>
                Upload multiple documents at once using JSON or CSV format
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex gap-2 items-center">
                <input
                  type="file"
                  accept=".json,.csv"
                  onChange={(e) => setBulkImportFile(e.target.files[0])}
                  className="flex-1 p-2 border border-amber-200 rounded"
                />
                <Button 
                  onClick={handleBulkImport} 
                  disabled={!bulkImportFile}
                  className="bg-amber-600 hover:bg-amber-700 text-white"
                >
                  Import
                </Button>
              </div>
            </CardContent>
          </Card>

          {/* Documents List */}
          <Card className="border-amber-200">
            <CardHeader>
              <CardTitle>Legal Documents ({documents.length})</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-96">
                <div className="space-y-4">
                  {documents.map((doc, index) => (
                    <div key={index} className="p-4 bg-amber-50 rounded border border-amber-200">
                      <div className="flex justify-between items-start mb-2">
                        <h4 className="font-semibold text-gray-900">{doc.source_title}</h4>
                        <div className="flex gap-2">
                          <Badge variant="outline" className="text-xs">{doc.legal_domain}</Badge>
                          <Badge variant="outline" className="text-xs">{doc.document_type}</Badge>
                          <Badge variant={doc.status === 'active' ? 'default' : 'secondary'} className="text-xs">
                            {doc.status}
                          </Badge>
                        </div>
                      </div>
                      <p className="text-sm text-gray-600 mb-2">
                        <strong>{doc.act_or_rule}</strong> - {doc.article_or_section}
                      </p>
                      <p className="text-sm text-gray-700 mb-2 line-clamp-2">
                        {doc.text_snippet.substring(0, 200)}...
                      </p>
                      {doc.tags && doc.tags.length > 0 && (
                        <div className="flex gap-1 flex-wrap">
                          {doc.tags.map((tag, tagIndex) => (
                            <Badge key={tagIndex} variant="secondary" className="text-xs">
                              {tag}
                            </Badge>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="statistics" className="space-y-6">
          {statistics && (
            <>
              {/* Overview Stats */}
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Card className="border-amber-200">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-600">Total Documents</p>
                        <p className="text-2xl font-bold text-amber-600">{statistics.total_documents}</p>
                      </div>
                      <Database className="h-8 w-8 text-amber-600" />
                    </div>
                  </CardContent>
                </Card>
                
                <Card className="border-amber-200">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-600">Active Documents</p>
                        <p className="text-2xl font-bold text-green-600">{statistics.active_documents}</p>
                      </div>
                      <FileText className="h-8 w-8 text-green-600" />
                    </div>
                  </CardContent>
                </Card>
                
                <Card className="border-amber-200">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-600">Legal Domains</p>
                        <p className="text-2xl font-bold text-blue-600">{statistics.by_domain.length}</p>
                      </div>
                      <Scale className="h-8 w-8 text-blue-600" />
                    </div>
                  </CardContent>
                </Card>
                
                <Card className="border-amber-200">
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-600">Document Types</p>
                        <p className="text-2xl font-bold text-purple-600">{statistics.by_document_type.length}</p>
                      </div>
                      <BookOpen className="h-8 w-8 text-purple-600" />
                    </div>
                  </CardContent>
                </Card>
              </div>

              {/* Domain Distribution */}
              <Card className="border-amber-200">
                <CardHeader>
                  <CardTitle>Documents by Legal Domain</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {statistics.by_domain.map((item, index) => (
                      <div key={index} className="flex items-center justify-between p-3 bg-amber-50 rounded">
                        <span className="font-medium">{item._id}</span>
                        <Badge variant="outline" className="border-amber-300 text-amber-700">
                          {item.count} documents
                        </Badge>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Document Type Distribution */}
              <Card className="border-amber-200">
                <CardHeader>
                  <CardTitle>Documents by Type</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {statistics.by_document_type.map((item, index) => (
                      <div key={index} className="flex items-center justify-between p-3 bg-amber-50 rounded">
                        <span className="font-medium">{item._id}</span>
                        <Badge variant="outline" className="border-amber-300 text-amber-700">
                          {item.count} documents
                        </Badge>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </>
          )}
        </TabsContent>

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
                <h3 className="font-semibold text-gray-900">Document Management</h3>
                <p className="text-sm text-gray-600">
                  Add, edit, and organize Nepal legal documents systematically
                </p>
              </div>
              <div className="space-y-2">
                <div className="w-12 h-12 bg-amber-100 rounded-full flex items-center justify-center mx-auto">
                  <AlertCircle className="h-6 w-6 text-amber-600" />
                </div>
                <h3 className="font-semibold text-gray-900">Scalable Framework</h3>
                <p className="text-sm text-gray-600">
                  Built for gradual expansion of Nepal's legal corpus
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