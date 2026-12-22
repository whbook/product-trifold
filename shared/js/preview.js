const sheet = new URLSearchParams(location.search).get("sheet");
if (sheet) document.documentElement.dataset.sheet = sheet;
