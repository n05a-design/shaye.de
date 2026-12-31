// Exposed only to the isolated synthetic renderer.
import routes from './projection.json';
export const distributionOrigin = 'https://portfolio.invalid';
export const primaryNav = routes;
export const footerNav = routes.slice(0,1);
export const link = (slug:string)=>slug ? '/'+slug+'/' : '/';
export const activeSectionFor = (slug:string)=>slug;
const variant = {parent:'schrift',id:'Probe',name:'Probe',axes:{}};
export const site = {defaultDisplayFont:variant,labMotionFont:variant,familyConfig:{}};
export const db = {variants:[variant],media:{
  form:{sizes:[{url:'/blue.webp',width:480,height:320},{url:'/wide.webp',width:960,height:540}]}
}};
export const plates = {journal:['Form und Fläche']};
export const captionFor = ()=>null;
export const editorial = {studie:{label:'Synthetische Studie'}};
export const layouts = {studie:{tone:'paper',modules:[
  {type:'split',asset:'form'}, {type:'video',videos:['film']}
]}};
export const videoById = ()=>({url:'/clip.webm',poster:'form',duration:1.2});
export const headings = {};
export const axisLabel = (label:string)=>label;
export const variantById = ()=>variant;
export const buildRouteFontCSS = ({slug})=> slug==='schrift'
  ? '@font-face{font-family:Probe;src:url(/sample.woff2)}' : '';
