# Lifecycle gate successor

Parent da66804ea522893a8f6d4b13145c3d9429bc94ec. Run 46332881344/job 141566521818 blocked during action preparation by full-SHA policy; no tests ran. Reuse checkout SHA from ci-android-atlas-consumer.yml at parent. Also allocate latch before obtaining worker lease, so allocation failure cannot strand admission. No change to output algorithm or protection. Rollback revert this commit. claim_allowed=false; gate NOT_RUN at write.
