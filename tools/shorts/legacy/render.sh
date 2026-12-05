set -e
cd /home/claude/bearball
rm -rf out; mkdir -p out
for s in s1 s2 s3 s4 s5 s6; do
  python3 compose.py $s
  ffmpeg -loglevel error -y -framerate 30 -i out/$s/%04d.jpg -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -r 30 out/$s.tmp.mp4
  mv out/$s.tmp.mp4 out/$s.mp4
done
printf "file 's1.mp4'\nfile 's2.mp4'\nfile 's3.mp4'\nfile 's4.mp4'\nfile 's5.mp4'\nfile 's6.mp4'\n" > out/list.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i out/list.txt -c copy out/video.tmp.mp4 && mv out/video.tmp.mp4 out/video.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 out/video.mp4
