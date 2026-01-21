const fs = require('fs');
const path = require('path');

try {
  const requirements = fs.readFileSync(path.join(process.cwd(), 'requirements.txt'), 'utf8');
  const lines = requirements.split('\n').filter(line => line.trim() !== '' && !line.startsWith('#'));

  let hasError = false;
  lines.forEach(line => {
    // Sprawdzamy, czy linia zawiera pakiet bez wersji (tylko nazwa)
    if (line.trim().match(/^[a-zA-Z0-9\-_]+$/)) {
      console.error(`Package ${line} does not have a version specified.`);
      hasError = true;
    }
  });

  if (hasError) {
    process.exit(1);
  } else {
    console.log('All packages in requirements.txt are version pinned.');
  }
} catch (error) {
  console.error('Error reading requirements.txt:', error.message);
  process.exit(1);
}