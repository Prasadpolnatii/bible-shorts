#include "../lens/grey.h"
int main() {
  loadScore("out/g3-clock.json");
  float start = film(at("clap")), end = film(at("guard"));
  V3 prev = rideCam(start).p;
  double distance = 0;
  for (int i = 1; i <= 3000; i++) {
    V3 next = rideCam(mix(start, end, i/3000.f)).p;
    distance += len(next - prev);
    prev = next;
  }
  double speed = distance / (end - start);
  printf("rideCam %.2f m in %.3f s, %.2f m/s\n", distance, end-start, speed);
  return !(speed > 330 && speed < 350 && fabs(end-start-2.61) < .0001);
}
