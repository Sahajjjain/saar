import {defineConfig} from 'vite';
import {resolve} from 'node:path';
export default defineConfig({server:{proxy:{'/api':'http://127.0.0.1:8000'}},build:{rollupOptions:{input:resolve(process.cwd(),'react18.html')}}});
