function hms(t){ return sprintf("%d:%02d:%02d", int(t/3600), int((t%3600)/60), int(t%60)) }
/pts_time/ { split($3,a,":"); t=a[2]+0 }
/RMS_level/ {
  split($0,a,"="); v=a[2]+0; if(v<-90) v=-90
  m=int(t/60); s[m]+=v; c[m]++
  # 1s values; store for 20s windows
  w=int(t/20); ws[w]+=v; wc[w]++
  if(t>maxt) maxt=t
}
END{
  for(m=0;m<=int(maxt/60);m++) if(c[m]) printf "MIN %s %.1f\n", hms(m*60), s[m]/c[m]
  for(w in ws) if(wc[w]) printf "WIN %d %.2f\n", w*20, ws[w]/wc[w] > "win.tsv"
}
