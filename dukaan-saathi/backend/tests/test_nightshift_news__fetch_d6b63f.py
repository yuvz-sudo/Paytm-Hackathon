"""Test for the _fetch function in news service."""

from unittest.mock import patch, MagicMock

from app.services.news import _fetch


def test_fetch_exercises_all_lines():
    """Test that _fetch exercises all lines in the function including HTTP request and XML parsing."""
    
    # Mock XML response with sample data matching the exact lines in _fetch function
    mock_xml_response = '''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <item>
      <title>Sample News Title - Source Name</title>
      <source>Source Name</source>
      <pubDate>Mon, 01 Jan 2024 12:00:00 +0000</pubDate>
      <link>https://example.com/news1</link>
    </item>
    <item>
      <title>Another News Title</title>
      <source>Another Source</source>
      <pubDate>Tue, 02 Jan 2024 13:00:00 +0000</pubDate>
      <link>https://example.com/news2</link>
    </item>
    <item>
      <title>News without source</title>
      <pubDate>Wed, 03 Jan 2024 14:00:00 +0000</pubDate>
      <link>https://example.com/news3</link>
    </item>
  </channel>
</rss>'''

    # Mock httpx client to return our test XML
    with patch('app.services.news._http') as mock_http:
        mock_response = MagicMock()
        mock_response.text = mock_xml_response
        mock_response.raise_for_status.return_value = None
        mock_client = MagicMock()
        mock_client.get.return_value = mock_response
        mock_http.return_value = mock_client
        
        # Call _fetch with a test query - this exercises lines 96-112
        result = _fetch("test query")
        
        # Verify all the expected results from the function's logic
        assert len(result) == 3  # Line 99, 100, 111
        
        # First item: title stripped of source (lines 103-104)
        assert result[0]["title"] == "Sample News Title"  # Line 104
        assert result[0]["source"] == "Source Name"  # Line 102
        assert result[0]["link"] == "https://example.com/news1"  # Line 109
        assert result[0]["published"] is not None  # Line 106-108 (parsed date)
        
        # Second item: no title suffix to strip (lines 103-104)
        assert result[1]["title"] == "Another News Title"  # Line 101
        assert result[1]["source"] == "Another Source"  # Line 102
        assert result[1]["link"] == "https://example.com/news2"  # Line 109
        
        # Third item: no source, should default to "News" (line 102)
        assert result[2]["title"] == "News without source"  # Line 101
        assert result[2]["source"] == "News"  # Line 102
        assert result[2]["link"] == "https://example.com/news3"  # Line 109
        
        # Verify HTTP call was made with correct parameters (line 96)
        mock_client.get.assert_called_once_with(
            "https://news.google.com/rss/search",
            params={
                "q": "test query when:10d", 
                "hl": "en-IN", 
                "gl": "IN", 
                "ceid": "IN:en"
            }
        )