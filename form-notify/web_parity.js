// ブラウザ版（docs/form-notify/index.html）の build を node で動かし、Python版と同じコードが出るか確かめる（テスト用）
const fs=require('fs');const html=fs.readFileSync(process.argv[2],'utf8');
const scr=html.split('<script>')[1].split('</script>')[0];
const pre=scr.split('$("make")')[0].replace('const $ = id => document.getElementById(id);','');
const f=new Function('TPLsrc', pre.replace('let TPL = null;','let TPL = TPLsrc;')+'; return build;');
const build=f(fs.readFileSync(process.argv[3],'utf8'));
console.log(build(...JSON.parse(process.argv[4])));
