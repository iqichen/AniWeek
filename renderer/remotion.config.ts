import {Config} from '@remotion/cli/config';
import {existsSync} from 'node:fs';

const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
if (existsSync(chrome)) Config.setBrowserExecutable(chrome);
