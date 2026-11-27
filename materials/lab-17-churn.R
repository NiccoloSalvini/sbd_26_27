# Lecture 17 lab — churn, the same four steps · SOLUTION
# Tuesday 17 November 2026. Runs top to bottom; numbers in the comments are what
# it printed on R 4.5, rpart 4.1, ranger 0.18.0. Packages: rpart, ranger (no others).

library(rpart)
library(ranger)

d <- read.csv("https://sbd-26-27.netlify.app/materials/churn.csv", stringsAsFactors = TRUE)
# or the copy on Blackboard (folder Prof. Salvini): d <- read.csv("churn.csv", stringsAsFactors = TRUE)
d$id <- NULL                               # an identifier, not a predictor
dim(d)                                     # 7000 rows, 19 columns: 18 predictors + churn
mean(d$churn == "yes")                     # 0.285

# ---- 1 · Split 70/30, stratified on churn -----------------------------------
# Draw 70% of the churners and 70% of the stayers separately:
# both parts keep the 28.5% share.
set.seed(1)
yes <- which(d$churn == "yes"); no <- which(d$churn == "no")
tr  <- c(sample(yes, round(0.7 * length(yes))), sample(no, round(0.7 * length(no))))
train <- d[tr, ]; test <- d[-tr, ]
c(mean(train$churn == "yes"), mean(test$churn == "yes"))   # 0.285 0.285

y <- as.numeric(test$churn == "yes")       # 1 = churned, on the 30%

# three numbers for every model, from its probability of churn on the 30%
accuracy <- function(p) mean((p > 0.5) == y)
auc <- function(p) {                       # share of (churner, stayer) pairs ranked right
  r <- rank(p); n1 <- sum(y); n0 <- length(y) - n1
  (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0)
}
logloss <- function(p) { p <- pmin(pmax(p, 1e-6), 1 - 1e-6); -mean(y * log(p) + (1 - y) * log(1 - p)) }
score <- function(p) round(c(accuracy = accuracy(p), AUC = auc(p), logloss = logloss(p)), 3)

# ---- 2 · Logistic regression: the baseline nobody may skip -------------------
lg   <- glm(churn ~ ., data = train, family = binomial)
p_lg <- predict(lg, test, type = "response")
score(p_lg)                                # accuracy 0.762 · AUC 0.776 · log-loss 0.496

# ---- 3 · A pruned tree: print it, read it -------------------------------------
set.seed(17)
big <- rpart(churn ~ ., data = train, method = "class")
printcp(big)
cpt   <- big$cptable
best  <- which.min(cpt[, "xerror"])
limit <- cpt[best, "xerror"] + cpt[best, "xstd"]           # 1-SE rule, as on Friday
small <- which(cpt[, "xerror"] < limit)[1]
tree  <- prune(big, cp = cpt[small, "CP"])
print(tree)                                # 6 leaves
# The cp table has two rows only (0 and 5 splits): rpart's own cp = 0.01 already stopped the tree,
# and 1-SE keeps those 5 splits. Here pruning changes nothing; on Monday's births it did.
# First question: contract. One- and two-year contracts: 14% churn.
# Month-to-month: 41%; then tech_support, tenure_months, support_calls, internet.
p_tree <- predict(tree, test)[, "yes"]
score(p_tree)                              # accuracy 0.732 · AUC 0.690 · log-loss 0.546

# ---- 4 · A random forest, default m; then m = p/3 -------------------------------
p <- ncol(train) - 1                       # 18 predictors
rf4 <- ranger(churn ~ ., data = train, num.trees = 500, probability = TRUE,
              importance = "impurity", seed = 17)                  # default m = floor(sqrt(18)) = 4
rf6 <- ranger(churn ~ ., data = train, num.trees = 500, probability = TRUE,
              mtry = floor(p / 3), importance = "impurity", seed = 17)   # m = 6
c(m4 = rf4$prediction.error, m6 = rf6$prediction.error)   # OOB Brier: 0.1709 · 0.1716
# keep the lower OOB error: m = 4, the default. (The test set is not used to choose.)
rf <- rf4
p_rf <- predict(rf, test)$predictions[, "yes"]
score(p_rf)                                # accuracy 0.743 · AUC 0.757 · log-loss 0.514

# ---- 5 · One table, on the 30% --------------------------------------------------
rbind(logistic = score(p_lg), tree = score(p_tree), forest = score(p_rf))
#           accuracy   AUC logloss
# logistic     0.762 0.776   0.496
# tree         0.732 0.690   0.546
# forest       0.743 0.757   0.514

# ---- 6 · The forest's importance next to the tree's first questions --------------
round(sort(rf$variable.importance, decreasing = TRUE), 1)
# monthly_charge 221 · contract 191 · tenure_months 188 · data_gb 185 · support_calls 81 · payment 62 …
# Partly. contract and tenure_months are near the top of both. monthly_charge and data_gb lead the
# forest but are not in the tree: numeric columns with many cut points are used in many small
# questions, and impurity importance rewards that. tech_support, the tree's second question, is
# lower in the forest. Importance says how much a column is used, not in which direction.

# ---- Deliverable: first paragraph (a model answer) -------------------------------
# "We deploy the logistic regression. On the 30% it is the best on all three numbers
# (AUC 0.776 against 0.757 for the forest and 0.690 for the tree), and it is also the one
# the retention team can read: each coefficient says how a contract, a support call or a
# month of tenure moves the odds of leaving. The forest beats the tree, as averaging
# should, but not the line: when the effects add up on the log-odds a straight line has
# nothing left for trees to find. 'Most accurate' was not the reason; it agreed with the
# reason."

# ---- Deliverable: second paragraph, the hospital (a model answer) ------------------
# "For 30-day readmission the same pipeline, but not the same 0.5 cut. A missed
# readmission costs a patient back in a bed; a false alarm costs a nurse's phone call. So
# we lower the cut and call more patients, accepting false alarms to miss fewer. And the
# score must be explained to doctors, nurses and the patient: unless the forest is clearly
# better on the held-out patients, we keep the model whose reasons can be said aloud."
