# Nepal Legal Document Bulk Import Guide

## Overview
This guide explains how to bulk import Nepal legal documents into the NyayaSathi system using JSON or CSV formats.

## Supported Formats

### 1. JSON Format
Upload a JSON file containing an array of legal documents. Each document should have the following structure:

```json
[
  {
    "source_title": "Constitution of Nepal",
    "act_or_rule": "Constitution of Nepal 2015",
    "article_or_section": "Article 19",
    "gazette_issue_and_date": "Nepal Gazette Part 3, Vol. 72, No. 6, 2072/6/3 (September 20, 2015)",
    "language": "en",
    "text_snippet": "Full text of the legal provision...",
    "url": "https://www.lawcommission.gov.np/...",
    "tags": ["tag1", "tag2", "tag3"],
    "legal_domain": "Constitutional Law",
    "document_type": "Constitution",
    "effective_date": "2015-09-20",
    "status": "active",
    "parent_document": "optional_parent_id"
  }
]
```

### 2. CSV Format
Upload a CSV file with the following headers:

```csv
source_title,act_or_rule,article_or_section,gazette_issue_and_date,language,text_snippet,url,tags,legal_domain,document_type,effective_date,status,parent_document
"Constitution of Nepal","Constitution of Nepal 2015","Article 19","Nepal Gazette Part 3, Vol. 72, No. 6, 2072/6/3 (September 20, 2015)","en","Full text...","https://...","tag1,tag2,tag3","Constitutional Law","Constitution","2015-09-20","active",""
```

## Required Fields
- **source_title**: Name of the legal document source
- **act_or_rule**: Full name of the act or rule
- **article_or_section**: Specific article or section reference
- **text_snippet**: Full text content of the legal provision
- **legal_domain**: Must be one of the predefined legal domains
- **document_type**: Must be one of the predefined document types
- **language**: "en", "ne", or "mixed"
- **status**: "active", "repealed", or "amended"

## Optional Fields
- **gazette_issue_and_date**: Nepal Gazette reference
- **url**: Link to official source
- **tags**: Comma-separated list of keywords
- **effective_date**: Date when the law became effective (YYYY-MM-DD format)
- **parent_document**: ID of parent document (for amendments/rules)

## Legal Domains
Choose from these predefined domains:
- Constitutional Law
- Civil Law
- Criminal Law
- Administrative Law
- Commercial Law
- Family Law
- Property Law
- Labor Law
- Tax Law
- Environmental Law
- Immigration Law
- International Law
- Human Rights
- Banking Law
- Insurance Law
- Intellectual Property
- Media Law
- Election Law
- Local Government
- Education Law
- Health Law

## Document Types
Choose from these predefined types:
- Constitution
- Act
- Rule
- Regulation
- Ordinance
- Notification
- Circular
- Directive
- Policy
- Supreme Court Decision
- High Court Decision
- Administrative Order
- Treaty
- Agreement
- Convention

## Import Process

1. **Prepare Your File**: Create JSON or CSV file with legal documents
2. **Validate Content**: Ensure all required fields are present
3. **Upload File**: Use the bulk import feature in the Documents tab
4. **Review Results**: Check import summary for any errors
5. **Verify Data**: Review imported documents in the database

## Best Practices

### Data Quality
- Use consistent naming conventions
- Include complete gazette references where available
- Add comprehensive tags for better searchability
- Ensure text snippets contain complete legal provisions

### Organization
- Group related documents by legal domain
- Use parent_document field for amendments and rules
- Maintain chronological order for amendments
- Include effective dates for proper version control

### Citation Format
Follow Nepal legal citation standards:
- Acts: "Act Name Year (BS Year)"
- Rules: "Rule Name Year (BS Year)"
- Constitution: "Constitution of Nepal 2015"
- Gazette: "Nepal Gazette Part X, Vol. Y, No. Z, Date"

## Error Handling

Common import errors and solutions:

1. **Missing Required Fields**: Ensure all mandatory fields are filled
2. **Invalid Domain/Type**: Use only predefined values from the lists above
3. **Date Format**: Use YYYY-MM-DD format for dates
4. **Tag Format**: Use comma-separated values for tags in CSV
5. **Encoding Issues**: Ensure UTF-8 encoding for Nepali text

## Example Import Files

### Sample JSON File
See `/app/sample_documents.json` for a complete example with 10 diverse Nepal legal documents.

### Sample CSV Template
Download template from the application's Documents tab → "Download Template" button.

## Validation Rules

The system validates:
- Required field presence
- Legal domain and document type values
- Date format correctness
- Tag format for CSV files
- Text length limits
- URL format (if provided)

## Post-Import Verification

After successful import:
1. Check document count in Statistics tab
2. Test search functionality with imported documents
3. Verify citations and references are correct
4. Test query responses include new documents
5. Review any error messages and fix problematic entries

## Troubleshooting

### Large File Imports
- Split large files into smaller batches (recommended: 100-500 documents per file)
- Monitor system resources during import
- Use JSON format for better performance with large datasets

### Duplicate Prevention
- The system allows duplicate entries by design for different versions
- Use unique identifiers in source_title and article_or_section combinations
- Check existing documents before importing to avoid redundancy

### Character Encoding
- Use UTF-8 encoding for files containing Nepali text
- Ensure special characters in legal text are properly encoded
- Test with small samples before bulk importing

For technical support or questions about the import process, refer to the system documentation or contact the development team.