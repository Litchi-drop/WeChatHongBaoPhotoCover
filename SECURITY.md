# Security

The standalone `index.html` runs in the browser. The rules, examples and code are embedded, and its content security policy blocks network connections. Images stay in memory during processing. The page remembers the theme if local storage is available. Files you export go to the browser's download location.

The optional `hongbao-cover demo` server listens on `127.0.0.1` only. Its page sends the dropped file to that process. Don't expose the port.

There is no account, no token, and no upload. If you find a way for a crafted image to crash the checker, open an issue with the file if you can share it. Don't send anyone else's client artwork.
