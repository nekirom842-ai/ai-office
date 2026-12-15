function hms(t){ return sprintf("%d:%02d:%02d", int(t/3600), int((t%3600)/60), int(t%60)) }
/silence_end/ {
  e=$5; d=$8; n++; tot+=d
  if(d>=10){n10++; t10+=d}
  if(d>=30){n30++; t30+=d}
  if(d>=60) printf "LONG %s - %s (%.0fs)\n", hms(e-d), hms(e), d
  # 10-minute buckets of silence
  b=int((e-d)/600); bs[b]+=d
}
END{
  printf "silences>=5s: %d total %.0fs | >=10s: %d %.0fs | >=30s: %d %.0fs\n",n,tot,n10,t10,n30,t30
  for(i=0;i<=27;i++) printf "BUCKET %s silence %.0fs\n", hms(i*600), bs[i]
}
