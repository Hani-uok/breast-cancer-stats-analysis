import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const {Presentation,PresentationFile,FileBlob}=await import(pathToFileURL(process.env.ARTIFACT_MODULE).href);
const root=process.cwd();
const p=Presentation.create({slideSize:{width:1280,height:720}});
const navy='#123743',teal='#008D86',rose='#CE5472',gray='#405E69',light='#F2F6F8',white='#FFFFFF';
function text(s,name,str,x,y,w,h,size=22,color=navy,bold=false){
  let q=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});
  q.text=str;q.text.style={fontFamily:'Arial',fontSize:size+'pt',color,bold};return q;
}
function rect(s,x,y,w,h,fill){s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:'none',width:0}})}
const source='Source: UCI Breast Cancer Wisconsin (Diagnostic), 1993, DOI 10.24432/C5DW2B';
function slide(title,subtitle,section){
 const s=p.slides.add();s.background.fill=white;rect(s,0,0,1280,13,teal);
 text(s,'Kicker',section.toUpperCase(),68,36,1150,34,12,teal,true);text(s,'Title',title,65,72,1150,78,31,navy,true);
 if(subtitle)text(s,'Subtitle',subtitle.replace(/\.$/,''),68,148,1148,65,17,gray);
 text(s,'Source',source,68,672,1080,28,10,gray);text(s,'Page',String(p.slides.items.length),1170,670,50,30,10,teal,true);return s;
}
function info(s,head,body,x,y,w){text(s,'Panel heading',head,x,y,w,42,20,teal,true);text(s,'Evidence',body,x,y+50,w,135,18,navy)}
async function image(s,file,x,y,w,h){
 const data=await fs.readFile(path.join(root,file));s.images.add({blob:data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),contentType:'image/png',alt:file,fit:'contain',position:{left:x,top:y,width:w,height:h}})
}
function notes(s,str){s.speakerNotes.text=['Notes',str,'Sources','UCI data: https://doi.org/10.24432/C5DW2B; computations in analysis.ipynb.']}
{
 const s=p.slides.add();s.background.fill=navy;rect(s,0,0,25,720,teal);
 text(s,'Kicker','KOYA UNIVERSITY  /  SOFTWARE ENGINEERING',72,68,1140,44,17,'#93D5CF',true);
 text(s,'Title','Breast Cancer Wisconsin\nStatistical Analysis',68,155,1120,200,42,white,true);
 text(s,'Subtitle','Probability and Statistics  |  Diagnostic dataset',72,365,1080,65,23,'#C9E4E4');
 text(s,'Team','Hani Mohamad    Haryad Ardalan    Hastyar Majid',72,535,1130,52,21,white,true);
 text(s,'Instructor','Mr. Kewan   ·   December 2026',72,594,1100,40,17,'#C9E4E4');
 notes(s,'Introduce our research questions: measurement differences, probability, and statistical testing. No classification model is used.');
}
{
 const s=slide('569 observations, 30 measurement features','Each row includes a diagnostic label and quantitative characteristics of cell nuclei.','Dataset exploration');
 s.charts.add('bar',{position:{left:64,top:220,width:675,height:412},categories:['Benign','Malignant'],series:[{name:'Cases',values:[357,212],fill:teal,points:[{idx:1,fill:rose}]}],hasLegend:false,dataLabels:{showValue:true,position:'outEnd',textStyle:{fontSize:'17pt'}},xAxis:{textStyle:{fontSize:'18pt'}},yAxis:{minimumScale:0,textStyle:{fontSize:'14pt'}}});
 info(s,'62.74% benign','357 benign and 212 malignant cases. These proportions describe this dataset.',775,240,410);
 info(s,'Data quality','0 missing cells\n0 duplicate records\n30 numerical variables + diagnosis',775,425,410);
 notes(s,'Ten nuclear measurements are summarized by mean, standard error and worst values. The scikit-learn data copy omits IDs.');
}
{
 const s=slide('Mean radius differs by diagnosis','Malignant observations have higher average radius and a wider spread.','Descriptive statistics');
 await image(s,'figures/box_plot.png',56,216,755,438);
 info(s,'Benign','Mean 12.1465\nSD 1.7805',842,244,345);
 info(s,'Malignant','Mean 17.4628\nSD 3.2040',842,415,345);
 notes(s,'Talk through median, quartiles, IQR outliers, mean, sample variance and standard deviation. Outliers are flags, not automatically errors.');
}
{
 const s=slide('The two radius distributions overlap','The histogram uses shared bin edges to compare the groups directly.','Visualization');
 await image(s,'figures/histogram.png',65,215,760,440);
 info(s,'Interpretation','Malignant radii tend to be larger, but the overlap means a single measurement cannot determine diagnosis.',835,262,360);
 notes(s,'Histogram shows counts. We can see an overall shift without claiming perfect separation.');
}
{
 const s=slide('Radius and perimeter move together','Both Pearson and Spearman correlations are strongly positive.','Visualization');
 await image(s,'figures/scatter_plot.png',65,216,760,440);
 info(s,'Pearson r = 0.9979','Linear association',845,250,340);info(s,'Spearman ρ = 0.9978','Rank association\nCorrelation is not causation.',845,415,340);
 notes(s,'The two features are geometrically related, so the strong correlation is expected. P-values are below machine precision.');
}
{
 const s=slide('Feature correlations reveal overlap','Pearson correlation ranges from −1 to +1.','Visualization');
 await image(s,'figures/heatmap.png',62,209,755,447);
 info(s,'Strong positive relationships','Radius, perimeter and area tend to vary together. These measurements provide related statistical information.',836,248,373);
 notes(s,'Explain that color and numerical coefficients show the direction and strength of linear association.');
}
{
 const s=slide('Conditional probability changes the denominator','A = malignant diagnosis; B = mean radius greater than 14 (illustrative).','Probability');
 info(s,'Basic probability','P(A) = 212/569 = 0.3726\nP(A complement) = 357/569 = 0.6274',75,236,550);
 info(s,'Joint probability','P(A and B) = 180/569 = 0.3163',675,236,530);
 info(s,'Conditional probability','P(A | B) = 180/232 = 0.7759',75,444,550);
 info(s,'Meaning','77.59% of the 232 observations above the threshold have a malignant label. This is not individual clinical risk.',675,444,530);
 notes(s,'Emphasize joint denominator 569 versus conditional denominator 232. The value 14 is illustrative rather than a clinical cutoff.');
}
{
 const s=slide('Binomial and normal distributions','Two different models answer two different probability questions.','Probability');
 info(s,'Binomial: n = 10, p = 0.3726','Independent draws with replacement\nP(X = 4) = 0.2469\nE(X) = np = 3.7258\nVar(X) = np(1−p) = 2.3377',70,237,565);
 info(s,'Normal: benign mean radius','Mean = 12.1465, SD = 1.7805\nP(10 ≤ X ≤ 14) = 0.7371\nObserved fraction = 0.7227\nShapiro p = 0.6680',665,237,545);
 text(s,'Conclusion','The fitted normal model is an approximation, and the Shapiro test does not reject normality at α = 0.05.',75,528,1120,96,18,gray);
 notes(s,'Binomial models counts; normal models continuous measurements. The normal model is not exact.');
}
{
 const s=slide('A 95% confidence interval estimates a mean','A simple random sample of 50 observations, selected with seed 42.','Inference');
 text(s,'Interval','[12.7058, 14.6566]',78,245,1120,125,46,teal,true);
 info(s,'Sample mean = 13.6812','Sample standard deviation = 3.4320\nStandard error = 0.4854',78,417,530);
 info(s,'t interval','Mean ± t* × SE\nUnder assumptions, 95% of repeated intervals capture the population mean.',665,417,530);
 notes(s,'The target population is comparable samples, and the available historical dataset is not a random global sample. This demonstration uses a usual t interval.');
}
{
 const s=slide('Hypothesis tests support group differences','At α = 0.05, reject H0 when the p-value falls below 0.05.','Inference');
 const rows=[['One-sample t','Mean radius = 14','0.3893','Fail to reject'],['Welch t','Group means equal','1.68 × 10⁻⁶⁴','Reject'],['Chi-square','Diagnosis independent of radius > 14','3.20 × 10⁻⁶¹','Reject'],['ANOVA','Group means equal','8.47 × 10⁻⁹⁶','Reject']];
 const cols=[75,360,790,1015], widths=[275,420,215,190];
 ['Test','Null hypothesis','p-value','Decision'].forEach((v,i)=>text(s,'Panel heading',v,cols[i],235,widths[i],42,17,teal,true));
 rows.forEach((r,j)=>{const y=300+j*78; if(j%2===0)rect(s,65,y-6,1150,64,light);r.forEach((v,i)=>text(s,'Table cell',v,cols[i],y,widths[i],64,16,navy,i===0))});
 notes(s,'Welch allows unequal variances. Classical ANOVA assumes equal variances, making Welch preferred here. Chi-square uses a 2x2 table. The one-sample test uses an illustrative benchmark.');
}
{
 const s=slide('Interactive statistics lab','Four tabs give live access to dataset statistics and probability calculations.','GUI demonstration');
 info(s,'Data Explorer','Preview, variable summary, diagnosis and outlier filters',78,236,550);
 info(s,'Descriptive & Visuals','Histogram, box plot, bar chart, scatter plot, heatmap and Q-Q plot',665,236,550);
 info(s,'Probability Calculator','Basic, complementary, joint, conditional, binomial and normal probabilities',78,433,550);
 info(s,'Hypothesis Testing Lab','Tests, alpha selection, live decisions and confidence intervals',665,433,550);
 notes(s,'Launch python app.py, demonstrate one variable and change a threshold and significance level.');
}
{
 const s=slide('Conclusions and limitations','Statistics explain patterns without establishing causal or clinical conclusions.','Discussion');
 info(s,'Main finding','Malignant observations have higher mean radius. Welch and chi-square support differences and association.',78,236,550);
 info(s,'Probability finding','The malignant fraction among cases above the illustrative radius threshold is higher than the overall fraction.',665,236,550);
 info(s,'Limitations','Historical sample, class imbalance, feature dependence, exploratory multiple tests and limited generalizability.',78,440,550);
 info(s,'Conclusion','Results describe this dataset. They cannot serve as a clinical diagnosis or global prevalence estimate.',665,440,550);
 notes(s,'Discuss the limits and thank the audience.');
}
{
 const s=p.slides.add();s.background.fill=navy;
 text(s,'Title','Thank you',70,226,1100,135,55,white,true);
 text(s,'Subtitle','Questions and live GUI demonstration',72,375,1130,65,25,'#C9E4E4');
 notes(s,'Invite questions.');
}
await fs.mkdir('deck_render',{recursive:true});
for(const [i,s] of p.slides.items.entries()){
 let blob=await p.export({slide:s,format:'png',scale:1});await fs.writeFile('deck_render/slide-'+String(i+1).padStart(2,'0')+'.png',new Uint8Array(await blob.arrayBuffer()));
}
const draft=await PresentationFile.exportPptx(p);await draft.save('presentation.pptx');
const reopened=await PresentationFile.importPptx(await FileBlob.load('presentation.pptx'));console.log('Reopened slide count:',reopened.slides.items.length);

